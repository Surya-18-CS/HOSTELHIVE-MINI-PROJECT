import os
import json
import re
from datetime import datetime
from app.services.ai_service import BaseAiService
from app.models import LostFoundItem, LostFoundAiAnalysis, LostFoundMatch
from app.extensions import db

class LostFoundAiService:
    """Intelligent vision and semantic matching for HostelHive Lost & Found module."""
    
    @classmethod
    def analyze_item(cls, item, image_path=None, user_id=None):
        """Analyzes an uploaded lost/found item photograph and description.
        Extracts structured visual characteristics.
        """
        # If Gemini with vision is available and image exists
        analysis_data = {
            'detected_object_type': item.item_name,
            'detected_category': item.category,
            'detected_color': item.color or 'Unspecified',
            'detected_brand': item.brand or 'Unspecified',
            'detected_shape': 'Standard',
            'detected_text': '',
            'features_summary': item.description,
            'is_fallback': True
        }
        
        # Check if Gemini API can be invoked for multimodal vision analysis
        api_key = os.getenv('GEMINI_API_KEY')
        if api_key and image_path and os.path.exists(image_path) and BaseAiService.is_module_enabled('vision_lost_found') and BaseAiService.is_internet_available():
            try:
                import google.generativeai as genai
                from PIL import Image
                
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel(os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite'))
                img = Image.open(image_path)
                
                prompt = f"""
Analyze this photograph of a lost/found item for a university hostel inventory system.
Student claims:
- Item Name: {item.item_name}
- Category: {item.category}
- Description: {item.description}

Provide a structured JSON output with these exact keys:
{{
  "detected_object_type": "Specific object name",
  "detected_category": "Mobile Phones | Wallets | Keys | Watches | Books | ID Cards | Bags | Electronics | Clothing | Other",
  "detected_color": "Dominant color(s)",
  "detected_brand": "Visible brand name or logo, or 'None identifiable'",
  "detected_shape": "Physical form factor / shape",
  "detected_text": "Any visible engraved or printed text/numbers, or 'None'",
  "features_summary": "Objective visual summary of distinguishing marks or wear"
}}
"""
                response = model.generate_content([prompt, img], request_options={"timeout": 8.0})
                if response and response.text:
                    clean_json = re.sub(r'```(?:json)?|```', '', response.text).strip()
                    parsed = json.loads(clean_json)
                    analysis_data.update(parsed)
                    analysis_data['is_fallback'] = False
            except Exception as e:
                # Fallback to text analysis
                analysis_data['features_summary'] = f"{item.description} (Visual fallback: text-analyzed)"
                
        # Save or update LostFoundAiAnalysis
        existing = LostFoundAiAnalysis.query.filter_by(item_id=item.id).first()
        if not existing:
            existing = LostFoundAiAnalysis(item_id=item.id)
            db.session.add(existing)
            
        existing.detected_object_type = analysis_data.get('detected_object_type', item.item_name)
        existing.detected_category = analysis_data.get('detected_category', item.category)
        existing.detected_color = analysis_data.get('detected_color', item.color or '')
        existing.detected_brand = analysis_data.get('detected_brand', item.brand or '')
        existing.detected_shape = analysis_data.get('detected_shape', '')
        existing.detected_text = analysis_data.get('detected_text', '')
        existing.features_summary = analysis_data.get('features_summary', item.description)
        existing.raw_ai_json = json.dumps(analysis_data)
        
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
            
        return existing

    @classmethod
    def match_item_against_catalog(cls, target_item):
        """Cross-matches a lost item against found items (or vice-versa).
        Creates LostFoundMatch entries with explainable scores and transparent matching reasons.
        """
        # Determine opposite catalog
        opposite_type = 'found' if target_item.report_type == 'lost' else 'lost'
        candidates = LostFoundItem.query.filter_by(report_type=opposite_type, status='open').all()
        
        created_matches = []
        target_text = f"{target_item.item_name} {target_item.description} {target_item.color or ''} {target_item.brand or ''}".lower()
        target_words = set(re.findall(r'\b[a-z]{3,}\b', target_text))
        
        for cand in candidates:
            score = 0.0
            reasons = []
            
            # 1. Category match (35 pts)
            if cand.category == target_item.category:
                score += 35.0
                reasons.append(f"Identical item category '{cand.category}'.")
                
            # 2. Color match (15 pts)
            if cand.color and target_item.color:
                if cand.color.strip().lower() in target_item.color.strip().lower() or target_item.color.strip().lower() in cand.color.strip().lower():
                    score += 15.0
                    reasons.append(f"Matching color specification ('{cand.color}').")
                    
            # 3. Brand match (20 pts)
            if cand.brand and target_item.brand:
                if cand.brand.strip().lower() == target_item.brand.strip().lower():
                    score += 20.0
                    reasons.append(f"Identical brand name detected: '{cand.brand}'.")
                    
            # 4. Text & Keyword Similarity (up to 20 pts)
            cand_text = f"{cand.item_name} {cand.description} {cand.color or ''} {cand.brand or ''}".lower()
            cand_words = set(re.findall(r'\b[a-z]{3,}\b', cand_text))
            common = target_words.intersection(cand_words)
            if common:
                kw_pts = min(len(common) * 4.0, 20.0)
                score += kw_pts
                reasons.append(f"Shared descriptive keywords ({', '.join(list(common)[:4])}).")
                
            # 5. Date compatibility (up to 10 pts)
            # Found date should generally be same day or after lost date
            days_diff = abs((cand.event_date - target_item.event_date).days)
            if days_diff <= 3:
                score += 10.0
                reasons.append(f"Compatible timeline within {days_diff} day(s) of reported event.")
            elif days_diff <= 7:
                score += 5.0
                reasons.append("Close chronological proximity (within 1 week).")
                
            # If target has AI analysis, check detected brand or object
            if hasattr(target_item, 'ai_analysis') and target_item.ai_analysis:
                if hasattr(cand, 'ai_analysis') and cand.ai_analysis:
                    if target_item.ai_analysis.detected_color and cand.ai_analysis.detected_color:
                        if target_item.ai_analysis.detected_color.lower() in cand.ai_analysis.detected_color.lower():
                            score += 5.0
                            reasons.append("AI Vision confirms similar color palette.")
                            
            final_score = min(round(score, 1), 100.0)
            
            # Threshold for suggestion: >= 40.0 pts
            if final_score >= 40.0:
                if final_score >= 75.0:
                    confidence = 'Strong Match'
                elif final_score >= 55.0:
                    confidence = 'Possible Match'
                else:
                    confidence = 'Low Confidence'
                    
                lost_id = target_item.id if target_item.report_type == 'lost' else cand.id
                found_id = cand.id if target_item.report_type == 'lost' else target_item.id
                
                # Check for existing match entry
                existing = LostFoundMatch.query.filter_by(
                    lost_item_id=lost_id,
                    found_item_id=found_id
                ).first()
                
                if not existing:
                    match_record = LostFoundMatch(
                        lost_item_id=lost_id,
                        found_item_id=found_id,
                        match_confidence=confidence,
                        match_score=final_score,
                        matching_reasons="; ".join(reasons),
                        status='suggested'
                    )
                    db.session.add(match_record)
                    created_matches.append(match_record)
                    
        if created_matches:
            try:
                db.session.commit()
            except Exception:
                db.session.rollback()
                
        return created_matches
