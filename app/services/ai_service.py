import os
import json
import time
import socket
import logging
from datetime import datetime
from flask import current_app
from app.extensions import db
from app.models import AiInteractionLog, AiModuleSetting

logger = logging.getLogger(__name__)

class BaseAiService:
    """Core AI client wrapping Google Gemini API with robust network checks,
    Founder module toggle controls, explainable fallback mechanisms, and interaction logging."""
    
    _internet_available = None
    _last_internet_check = 0
    _model_cooldown_until = {}
    
    @classmethod
    def is_internet_available(cls):
        now = time.time()
        # Cache reachability check for 60 seconds to minimize socket calls
        if cls._internet_available is not None and (now - cls._last_internet_check) < 60:
            return cls._internet_available
            
        try:
            # Check HTTPS connection to Google Generative Language API
            s = socket.create_connection(('generativelanguage.googleapis.com', 443), timeout=0.6)
            s.close()
            cls._internet_available = True
        except Exception:
            try:
                s = socket.create_connection(('8.8.8.8', 443), timeout=0.6)
                s.close()
                cls._internet_available = True
            except Exception:
                cls._internet_available = False
            
        cls._last_internet_check = now
        return cls._internet_available

    @classmethod
    def is_module_enabled(cls, module_code):
        """Check if Founder has enabled this AI module."""
        try:
            setting = AiModuleSetting.query.filter_by(module_code=module_code).first()
            if setting and not setting.is_enabled:
                return False
        except Exception:
            pass
        return True

    @classmethod
    def get_client(cls, module_code=None):
        api_key = current_app.config.get('GEMINI_API_KEY') or os.getenv('GEMINI_API_KEY')
        if not api_key:
            return None, None
            
        # Fast exit if offline
        if not cls.is_internet_available():
            return None, None
            
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            
            # Module-specific model or global configured model
            model_name = current_app.config.get('GEMINI_MODEL', 'gemini-3.5-flash')
            if module_code:
                try:
                    m_setting = AiModuleSetting.query.filter_by(module_code=module_code).first()
                    if m_setting and m_setting.model_override:
                        model_name = m_setting.model_override
                except Exception:
                    pass
                    
            model = genai.GenerativeModel(model_name)
            return model, model_name
        except Exception as e:
            logger.warning(f"Failed to initialize Gemini AI client: {e}")
            return None, None

    @classmethod
    def generate_content(cls, prompt, system_instruction=None, user_id=None, service_name="general_ai"):
        start_time = time.time()
        
        # Check module permission
        if not cls.is_module_enabled(service_name):
            logger.info(f"AI Module '{service_name}' is currently disabled in Founder Settings.")
            return None, True

        api_key = current_app.config.get('GEMINI_API_KEY') or os.getenv('GEMINI_API_KEY')
        if not api_key:
            cls._update_module_stats(service_name, is_fallback=True)
            return None, True

        if not cls.is_internet_available():
            cls._update_module_stats(service_name, is_fallback=True)
            return None, True

        # Determine candidate models to try in order
        configured_model = current_app.config.get('GEMINI_MODEL', 'gemini-3.5-flash')
        if service_name:
            try:
                m_setting = AiModuleSetting.query.filter_by(module_code=service_name).first()
                if m_setting and m_setting.model_override:
                    configured_model = m_setting.model_override
            except Exception:
                pass

        candidate_models = [configured_model]
        for fallback_m in ['gemini-3.5-flash', 'gemini-3.5-flash-lite', 'gemini-3.8-flash']:
            if fallback_m not in candidate_models:
                candidate_models.append(fallback_m)

        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
        except Exception as e:
            logger.warning(f"Failed to configure Gemini API: {e}")
            cls._update_module_stats(service_name, is_fallback=True)
            return None, True

        full_prompt = prompt
        if system_instruction:
            full_prompt = f"System Instruction: {system_instruction}\n\nTask:\n{prompt}"

        last_error = None
        now = time.time()
        active_candidates = [m for m in candidate_models if cls._model_cooldown_until.get(m, 0) <= now]
        if not active_candidates:
            active_candidates = candidate_models

        for model_name in active_candidates:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(full_prompt, request_options={"timeout": 6.0})
                latency = int((time.time() - start_time) * 1000)
                
                # Log successful AI call
                try:
                    log = AiInteractionLog(
                        user_id=user_id,
                        service_name=service_name,
                        prompt_preview=prompt[:300],
                        model_used=model_name,
                        is_fallback=False,
                        response_preview=response.text[:300] if hasattr(response, 'text') else 'OK',
                        latency_ms=latency
                    )
                    db.session.add(log)
                    db.session.commit()
                except Exception:
                    db.session.rollback()
                    
                cls._update_module_stats(service_name, is_fallback=False)
                return response.text, False
            except Exception as e:
                last_error = e
                cls._model_cooldown_until[model_name] = time.time() + 120
                logger.warning(f"Gemini API model '{model_name}' invocation error: {e}. Cooling down 120s and trying fallback model if available.")
                continue

        # If all candidate models failed
        latency = int((time.time() - start_time) * 1000)
        try:
            log = AiInteractionLog(
                user_id=user_id,
                service_name=service_name,
                prompt_preview=prompt[:300],
                model_used=candidate_models[0],
                is_fallback=True,
                response_preview=f"Error/Fallback: {str(last_error)[:200]}",
                latency_ms=latency
            )
            db.session.add(log)
            db.session.commit()
        except Exception:
            db.session.rollback()
            
        cls._update_module_stats(service_name, is_fallback=True)
        return None, True

    @classmethod
    def _update_module_stats(cls, module_code, is_fallback=False):
        try:
            setting = AiModuleSetting.query.filter_by(module_code=module_code).first()
            if setting:
                setting.total_invocations += 1
                if is_fallback:
                    setting.total_fallbacks += 1
                setting.last_invoked_at = datetime.utcnow()
                db.session.commit()
        except Exception:
            db.session.rollback()
