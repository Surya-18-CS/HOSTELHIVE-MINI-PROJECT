import os
import re
import logging
from datetime import datetime
from flask import current_app
from app.models import MovementNotificationLog, ParentContact
from app.extensions import db

logger = logging.getLogger(__name__)

class SmsService:
    """Manages automatic parent SMS notifications via Twilio, MSG91, or transparent Demo Mode."""

    @staticmethod
    def normalize_phone(phone_number):
        """Converts raw phone number into standard international E.164 format (e.g. +916362143473)."""
        if not phone_number:
            return ""
        clean = re.sub(r'[^\d+]', '', str(phone_number).strip())
        if not clean:
            return ""
        if not clean.startswith('+'):
            if len(clean) == 10:
                clean = f"+91{clean}"
            elif len(clean) == 12 and clean.startswith('91'):
                clean = f"+{clean}"
            else:
                clean = f"+{clean}"
        return clean
    
    @classmethod
    def send_exit_notification(cls, movement, student, parent_contact):
        """Constructs and dispatches parent alert (Telegram Bot / SMS) when student registers an exit."""
        if not parent_contact:
            logger.info(f"Skipping parent alert for student {student.student_id}: No parent contact record.")
            return None
            
        time_str = movement.actual_exit_at.strftime("%I:%M %p")
        date_str = movement.actual_exit_at.strftime("%d %B %Y")
        parent_name = parent_contact.parent_name or "Parent / Guardian"
        expected_str = movement.expected_return_at.strftime("%I:%M %p, %d %B %Y")

        # Rich HTML formatted message for Telegram
        telegram_message = (
            f"🚨 <b>HOSTELHIVE ALERT: GATE EXIT RECORDED</b> 🚪\n\n"
            f"Dear <b>{parent_name}</b>,\n\n"
            f"Your ward, <b>{student.full_name}</b> (Room <b>{student.room_number}</b>, {student.hostel.name} Hostel), "
            f"has checked <b>OUT</b> through the hostel security gate.\n\n"
            f"📍 <b>Destination:</b> {movement.destination}\n"
            f"📝 <b>Reason:</b> {movement.reason}\n"
            f"🕒 <b>Exit Timestamp:</b> {time_str} on {date_str}\n"
            f"⏰ <b>Expected Return By:</b> {expected_str}\n\n"
            f"🛡️ <i>HostelHive Student Security Monitoring</i>"
        )
        
        # Plain text message for SMS / generic fallback
        plain_message = (
            f"Dear {parent_name},\n\n"
            f"Your ward, {student.full_name}, from Room {student.room_number}, {student.hostel.name} Hostel, "
            f"has checked OUT of the hostel at {time_str} on {date_str}.\n"
            f"Destination: {movement.destination}\n"
            f"Expected Return: {expected_str}\n\n"
            f"– HostelHive Management"
        )
        
        tg_chat_id = getattr(parent_contact, 'telegram_chat_id', None)
        return cls._dispatch_sms(
            movement_id=movement.id,
            phone_number=parent_contact.parent_phone,
            message_type='exit_sms',
            message_body=plain_message,
            telegram_chat_id=tg_chat_id,
            telegram_message=telegram_message
        )
        
    @classmethod
    def send_return_notification(cls, movement, student, parent_contact):
        """Dispatches parent alert (Telegram Bot / SMS) when student checks back in."""
        if not parent_contact:
            return None
            
        actual_time = movement.actual_return_at or datetime.now()
        time_str = actual_time.strftime("%I:%M %p")
        date_str = actual_time.strftime("%d %B %Y")
        parent_name = parent_contact.parent_name or "Parent / Guardian"

        # Rich HTML formatted message for Telegram
        telegram_message = (
            f"✅ <b>HOSTELHIVE ALERT: SAFE RETURN RECORDED</b> 🏠\n\n"
            f"Dear <b>{parent_name}</b>,\n\n"
            f"Your ward, <b>{student.full_name}</b> (Room <b>{student.room_number}</b>, {student.hostel.name} Hostel), "
            f"has safely returned and checked <b>IN</b> through the security gate.\n\n"
            f"🕒 <b>Return Timestamp:</b> {time_str} on {date_str}\n"
            f"📍 <b>Returned From:</b> {movement.destination}\n\n"
            f"🛡️ <i>HostelHive Student Security Monitoring</i>"
        )

        plain_message = (
            f"Dear {parent_name},\n\n"
            f"Your ward, {student.full_name}, from Room {student.room_number}, {student.hostel.name} Hostel, "
            f"has safely returned to the hostel at {time_str} on {date_str}.\n\n"
            f"– HostelHive Management"
        )
        
        tg_chat_id = getattr(parent_contact, 'telegram_chat_id', None)
        return cls._dispatch_sms(
            movement_id=movement.id,
            phone_number=parent_contact.parent_phone,
            message_type='return_sms',
            message_body=plain_message,
            telegram_chat_id=tg_chat_id,
            telegram_message=telegram_message
        )
        
    @classmethod
    def _dispatch_sms(cls, movement_id, phone_number, message_type, message_body, telegram_chat_id=None, telegram_message=None):
        """Dispatches movement alerts exclusively via Telegram Bot."""
        normalized_phone = cls.normalize_phone(phone_number)
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN') or current_app.config.get('TELEGRAM_BOT_TOKEN')
        chat_id = telegram_chat_id or os.getenv('TELEGRAM_CHAT_ID') or current_app.config.get('TELEGRAM_DEFAULT_CHAT_ID')
        body_to_send = telegram_message or message_body

        # 1. Telegram Bot Delivery
        if bot_token and chat_id:
            if current_app.config.get('TESTING'):
                try:
                    import requests
                    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                    payload = {
                        "chat_id": str(chat_id).strip(),
                        "text": body_to_send,
                        "parse_mode": "HTML"
                    }
                    logger.info(f"[Telegram Bot Gateway] Dispatching alert to Telegram Chat ID {chat_id}...")
                    resp = requests.post(url, json=payload, timeout=4)
                    res_data = resp.json() if resp.status_code == 200 else {}
                    if resp.status_code == 200 and res_data.get('ok'):
                        msg_id = f"TG-{res_data.get('result', {}).get('message_id', int(datetime.now().timestamp()))}"
                        logger.info(f"[Telegram Bot Gateway] SUCCESS: Message delivered to Telegram Chat ID {chat_id}! ID: {msg_id}")
                        return cls._record_log(movement_id, str(chat_id), message_type, body_to_send, 'telegram', msg_id, 'SENT (TELEGRAM)', None)
                    else:
                        err_text = f"HTTP {resp.status_code}: {resp.text}"
                        logger.error(f"[Telegram Bot Gateway] Delivery failed: {err_text}")
                        return cls._record_log(movement_id, str(chat_id), message_type, body_to_send, 'telegram', None, 'FAILED', err_text)
                except Exception as e:
                    logger.error(f"[Telegram Bot Gateway] Connection error: {str(e)}")
                    return cls._record_log(movement_id, str(chat_id), message_type, body_to_send, 'telegram', None, 'FAILED', str(e))
            else:
                import threading
                log_entry = cls._record_log(movement_id, str(chat_id), message_type, body_to_send, 'telegram', None, 'DISPATCHING (TELEGRAM)', None)
                log_id = log_entry.id if log_entry else None
                app_obj = current_app._get_current_object()

                def _send_async(app_ref, target_log_id, tok, target_chat, text_body):
                    import requests
                    status_val = 'FAILED'
                    msg_id_val = None
                    err_val = None
                    try:
                        url = f"https://api.telegram.org/bot{tok}/sendMessage"
                        payload = {
                            "chat_id": str(target_chat).strip(),
                            "text": text_body,
                            "parse_mode": "HTML"
                        }
                        resp = requests.post(url, json=payload, timeout=4)
                        res_data = resp.json() if resp.status_code == 200 else {}
                        if resp.status_code == 200 and res_data.get('ok'):
                            msg_id_val = f"TG-{res_data.get('result', {}).get('message_id', int(datetime.now().timestamp()))}"
                            status_val = 'SENT (TELEGRAM)'
                            logger.info(f"[Telegram Bot Gateway] Async SUCCESS to Chat ID {target_chat}: {msg_id_val}")
                        else:
                            err_val = f"HTTP {resp.status_code}: {resp.text}"
                            logger.error(f"[Telegram Bot Gateway] Async delivery failed: {err_val}")
                    except Exception as exc:
                        err_val = str(exc)
                        logger.error(f"[Telegram Bot Gateway] Async connection error: {err_val}")

                    if target_log_id:
                        try:
                            with app_ref.app_context():
                                row = MovementNotificationLog.query.get(target_log_id)
                                if row:
                                    row.gateway_message_id = msg_id_val
                                    row.delivery_status = status_val
                                    row.error_message = err_val
                                    db.session.commit()
                        except Exception:
                            db.session.rollback()

                threading.Thread(
                    target=_send_async,
                    args=(app_obj, log_id, bot_token, chat_id, body_to_send),
                    daemon=True,
                    name="HostelHiveTelegramDispatch"
                ).start()
                return log_entry
        else:
            missing = []
            if not bot_token: missing.append('TELEGRAM_BOT_TOKEN')
            if not chat_id: missing.append('TELEGRAM_CHAT_ID')
            err = f"Telegram Bot credentials not configured in .env: Missing {', '.join(missing)}"
            logger.warning(f"[Telegram Bot Gateway] {err}")
            return cls._record_log(movement_id, str(chat_id or normalized_phone), message_type, body_to_send, 'telegram', None, 'FAILED', err)

    @classmethod
    def _record_log(cls, movement_id, recipient_phone, message_type, message_body, provider='demo', msg_id=None, status='SENT', error_msg=None, gateway_provider=None, gateway_message_id=None, delivery_status=None, error_message=None):
        gw_provider = gateway_provider or provider
        gw_msg_id = gateway_message_id or msg_id
        gw_status = delivery_status or status
        gw_error = error_message or error_msg
        
        log_entry = MovementNotificationLog(
            movement_id=movement_id,
            recipient_phone=recipient_phone,
            message_type=message_type,
            message_body=message_body,
            gateway_provider=gw_provider,
            gateway_message_id=gw_msg_id,
            delivery_status=gw_status,
            error_message=gw_error,
            sent_at=datetime.now()
        )
        db.session.add(log_entry)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
        return log_entry

    @classmethod
    def test_telegram_connection(cls, bot_token=None, chat_id=None):
        """Verifies Telegram bot token with getMe and optionally sends a handshake ping to chat_id."""
        token = bot_token or current_app.config.get('TELEGRAM_BOT_TOKEN') or os.getenv('TELEGRAM_BOT_TOKEN')
        target_chat = chat_id or current_app.config.get('TELEGRAM_DEFAULT_CHAT_ID') or os.getenv('TELEGRAM_CHAT_ID')
        if not token:
            return False, "TELEGRAM_BOT_TOKEN is not configured in .env."
        try:
            import requests
            resp = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=4)
            data = resp.json() if resp.status_code == 200 else {}
            if not data.get('ok'):
                return False, f"Telegram API error: {data.get('description', resp.text)}"
            bot_user = data.get('result', {}).get('username', 'Bot')
            if target_chat:
                test_msg = f"🔔 <b>HostelHive Telegram Alert Gateway Connected</b>\n\nBot @{bot_user} is active and ready to deliver real-time gate departure & return alerts to your device!"
                msg_resp = requests.post(
                    f"https://api.telegram.org/bot{token}/sendMessage",
                    json={"chat_id": str(target_chat).strip(), "text": test_msg, "parse_mode": "HTML"},
                    timeout=4
                )
                if msg_resp.status_code == 200 and msg_resp.json().get('ok'):
                    return True, f"Connected to @{bot_user} & test alert successfully delivered to Chat ID {target_chat}!"
                return True, f"Bot @{bot_user} is verified! (Chat notice: {msg_resp.text})"
            return True, f"Successfully authenticated bot as @{bot_user}!"
        except Exception as e:
            return False, f"Telegram connection error: {str(e)}"

    @classmethod
    def verify_and_activate_parent_chat(cls, chat_id, student, parent_contact=None):
        """Verifies a parent's Telegram Chat ID via Telegram Bot API and sends an activation confirmation."""
        token = os.getenv('TELEGRAM_BOT_TOKEN') or current_app.config.get('TELEGRAM_BOT_TOKEN')
        bot_username = os.getenv('TELEGRAM_BOT_USERNAME', 'MyHostelHive_bot')
        if not token:
            return False, "TELEGRAM_BOT_TOKEN is not configured on the server."

        clean_chat = str(chat_id or '').strip()
        if not re.fullmatch(r'-?\d{5,20}', clean_chat):
            return False, "Please enter a valid numeric Telegram Chat ID (e.g. 1771179710)."

        try:
            import requests
            me_resp = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=5)
            me_data = me_resp.json() if me_resp.status_code == 200 else {}
            if not me_data.get('ok'):
                return False, f"Telegram Bot check failed: {me_data.get('description', me_resp.text)}"

            bot_user = me_data.get('result', {}).get('username', bot_username)
            parent_name = parent_contact.parent_name if parent_contact else "Parent / Guardian"
            hostel_name = student.hostel.name if student and student.hostel else "Hostel"
            activation_msg = (
                f"✅ <b>HostelHive Parent Portal Activated!</b>\n\n"
                f"Dear <b>{parent_name}</b>,\n"
                f"Your Telegram alert bot (<b>@{bot_user}</b>) is now active for your ward:\n"
                f"👤 <b>Student:</b> {student.full_name} ({student.student_id})\n"
                f"🏢 <b>Hostel &amp; Room:</b> {hostel_name} Hostel • Room {student.room_number}\n\n"
                f"🔔 Real-time gate Check-Out &amp; Return alerts will arrive here immediately.\n"
                f"🔓 You can now continue into the Parent Portal."
            )
            send_resp = requests.post(
                f"https://api.telegram.org/bot{token}/sendMessage",
                json={"chat_id": clean_chat, "text": activation_msg, "parse_mode": "HTML"},
                timeout=6
            )
            send_data = send_resp.json() if send_resp.headers.get('content-type', '').startswith('application/json') else {}
            if send_resp.status_code == 200 and send_data.get('ok'):
                return True, f"Telegram Bot @{bot_user} verified and activated for Chat ID {clean_chat}!"

            desc = send_data.get('description', send_resp.text)
            return False, (
                f"Bot @{bot_user} could not reach Chat ID {clean_chat} ({desc}). "
                f"Please open @{bot_user} in Telegram, tap START first, and then try again."
            )
        except Exception as e:
            return False, f"Could not verify Telegram connection ({str(e)}). Ensure internet access or use the 1-Tap Telegram START link."

    @classmethod
    def get_auto_link(cls, student):
        """Generates the unique 1-Tap Deep Link for a student."""
        bot_username = os.getenv('TELEGRAM_BOT_USERNAME', 'MyHostelHive_bot')
        return f"https://t.me/{bot_username}?start=link_{student.id}"

    @classmethod
    def get_whatsapp_share_url(cls, student):
        """Generates a 1-tap WhatsApp message URL to share with parent."""
        import urllib.parse
        link = cls.get_auto_link(student)
        text = (
            f"Dear Parent,\n\n"
            f"Please tap the link below and press START on Telegram to automatically connect to HostelHive and receive real-time movement alerts for {student.full_name} ({student.hostel.name} Hostel, Room {student.room_number}):\n\n"
            f"{link}\n\n"
            f"(No manual setup required - just 1 tap on START!)"
        )
        return f"https://wa.me/?text={urllib.parse.quote(text)}"

    @classmethod
    def send_password_reset_link(cls, user, reset_url, telegram_chat_id=None):
        """Sends a 1-hour password reset link directly through the HostelHive In/Out Telegram Bot."""
        import html as _html
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN') or current_app.config.get('TELEGRAM_BOT_TOKEN')

        # Prefer explicit override or the configured In/Out bot chat; fall back to linked student parent chat if unset
        chat_id = (
            telegram_chat_id
            or getattr(user, 'telegram_chat_id', None)
            or os.getenv('TELEGRAM_CHAT_ID')
            or current_app.config.get('TELEGRAM_DEFAULT_CHAT_ID')
        )
        if not chat_id and getattr(user, 'student_profile', None):
            pc = ParentContact.query.filter_by(student_id=user.student_profile.id).first()
            if pc and pc.telegram_chat_id:
                chat_id = pc.telegram_chat_id

        if not bot_token:
            return False, "TELEGRAM_BOT_TOKEN is not configured in .env.", None
        if not chat_id:
            return False, "TELEGRAM_CHAT_ID is not configured for the In/Out bot.", None

        chat_str = str(chat_id).strip()
        masked_chat = f"***{chat_str[-4:]}" if len(chat_str) > 4 else chat_str

        safe_email = _html.escape(str(user.email or ''))
        safe_role = _html.escape(str(user.role or 'user').capitalize())
        safe_url = _html.escape(str(reset_url))

        message_html = (
            f"<b>HOSTELHIVE PASSWORD RESET</b>\n\n"
            f"A password reset was requested for:\n"
            f"<b>Account:</b> {safe_email} ({safe_role})\n"
            f"<b>Valid For:</b> 1 Hour\n\n"
            f"Open the link below to set your new password:\n"
            f"<a href=\"{safe_url}\">Reset Password Now</a>"
        )

        try:
            import requests
            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            resp = requests.post(
                url,
                json={"chat_id": chat_str, "text": message_html, "parse_mode": "HTML"},
                timeout=6
            )
            res_data = resp.json() if resp.status_code == 200 else {}
            if resp.status_code == 200 and res_data.get('ok'):
                msg_id = f"TG-{res_data.get('result', {}).get('message_id', int(datetime.now().timestamp()))}"
                logger.info(f"[Telegram Password Reset] Sent reset link for {user.email} to chat {masked_chat} ({msg_id}).")
                return True, msg_id, masked_chat
            err_text = f"HTTP {resp.status_code}: {resp.text}"
            logger.error(f"[Telegram Password Reset] Delivery failed: {err_text}")
            return False, err_text, None
        except Exception as e:
            logger.error(f"[Telegram Password Reset] Connection error: {str(e)}")
            return False, str(e), None

    @classmethod
    def _send_raw_telegram(cls, token, chat_id, message_html):
        """Helper to send a formatted message directly to a Telegram chat."""
        if not token or not chat_id:
            return False
        try:
            import requests
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            requests.post(
                url,
                json={"chat_id": str(chat_id).strip(), "text": message_html, "parse_mode": "HTML"},
                timeout=5
            )
            return True
        except Exception as e:
            logger.error(f"[Telegram Helper] Failed to send raw message: {e}")
            return False

    @classmethod
    def process_telegram_update(cls, app, update):
        """Processes an incoming Telegram update to auto-link parents and reply to commands."""
        message = update.get('message') or update.get('edited_message')
        if not message or not message.get('text'):
            return

        chat_id = message.get('chat', {}).get('id')
        sender_name = message.get('from', {}).get('first_name', 'Parent')
        text = message.get('text', '').strip()
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')

        if not chat_id or not bot_token:
            return

        with app.app_context():
            from app.models import StudentProfile, ParentContact
            from app.extensions import db

            # 1. Handle 1-Tap Auto-Link: /start link_<student_id>
            if text.startswith('/start link_'):
                target_str = text.replace('/start link_', '').strip()
                student = None
                if target_str.isdigit():
                    student = StudentProfile.query.get(int(target_str))
                if not student:
                    student = StudentProfile.query.filter_by(student_id=target_str).first()

                if student:
                    parent_contact = ParentContact.query.filter_by(student_id=student.id).first()
                    if not parent_contact:
                        parent_contact = ParentContact(
                            student_id=student.id,
                            parent_name=sender_name,
                            parent_phone=f"+TG{chat_id}",
                            telegram_chat_id=str(chat_id),
                            telegram_setup_required=False,
                            is_verified=True
                        )
                        db.session.add(parent_contact)
                    else:
                        parent_contact.telegram_chat_id = str(chat_id)
                        parent_contact.telegram_setup_required = False
                        parent_contact.is_verified = True

                    try:
                        db.session.commit()
                        logger.info(f"[Telegram Auto-Link] SUCCESS: Linked Parent {sender_name} (Chat ID {chat_id}) to Student {student.full_name} (ID: {student.id})")
                    except Exception as ex:
                        db.session.rollback()
                        logger.error(f"[Telegram Auto-Link] DB Commit error: {ex}")

                    welcome_msg = (
                        f"🎉 <b>Welcome to HostelHive, {sender_name}!</b>\n\n"
                        f"Your Telegram account is now <b>automatically connected</b> to your ward:\n"
                        f"👤 <b>Student:</b> {student.full_name}\n"
                        f"🏢 <b>Hostel &amp; Room:</b> {student.hostel.name} Hostel • Room {student.room_number}\n"
                        f"🆔 <b>Student ID:</b> {student.student_id}\n\n"
                        f"🔔 <i>Whenever {student.full_name} checks OUT or returns IN through the gate, "
                        f"you will receive an immediate real-time alert here.</i>\n\n"
                        f"✅ <b>You are all set! No further setup is required.</b>"
                    )
                    cls._send_raw_telegram(bot_token, chat_id, welcome_msg)
                else:
                    cls._send_raw_telegram(bot_token, chat_id, "⚠️ <i>Student record not found. Please ask your student for a fresh connection link.</i>")

            # 2. Handle /status command
            elif text.startswith('/status'):
                parent_contact = ParentContact.query.filter_by(telegram_chat_id=str(chat_id)).first()
                if parent_contact and parent_contact.student:
                    s = parent_contact.student
                    status_badge = "🟢 <b>INSIDE HOSTEL</b>" if s.current_movement_status == 'INSIDE' else "🟡 <b>CURRENTLY OUTSIDE</b>"
                    status_reply = (
                        f"📊 <b>Student Movement Status</b>\n\n"
                        f"👤 <b>Student:</b> {s.full_name}\n"
                        f"🏢 <b>Hostel:</b> {s.hostel.name} • Room {s.room_number}\n"
                        f"🚪 <b>Current Gate Status:</b> {status_badge}\n\n"
                        f"<i>HostelHive Smart Living System</i>"
                    )
                    cls._send_raw_telegram(bot_token, chat_id, status_reply)
                else:
                    cls._send_raw_telegram(bot_token, chat_id, "👋 Hello! To connect to your child's hostel profile, please use the 1-tap connection link sent by your ward.")

            # 3. Handle default /start without link parameter
            elif text == '/start':
                cls._send_raw_telegram(
                    bot_token,
                    chat_id,
                    f"👋 <b>Welcome to HostelHive Alert Bot!</b>\n\n"
                    f"To connect this Telegram chat to your ward, tap the 1-tap connection link sent by your student from their HostelHive dashboard.\n\n"
                    f"Your Telegram Chat ID: <code>{chat_id}</code>"
                )

    @classmethod
    def start_background_polling(cls, app):
        """Starts a background daemon thread that long-polls Telegram getUpdates for 1-tap deep links."""
        global _polling_started
        if _polling_started:
            return
        _polling_started = True

        import threading
        import time

        def _worker():
            logger.info("[Telegram Polling] Background auto-link worker initiated.")
            offset = 0
            while True:
                try:
                    token = os.getenv('TELEGRAM_BOT_TOKEN')
                    if not token:
                        time.sleep(5)
                        continue
                    import requests
                    url = f"https://api.telegram.org/bot{token}/getUpdates"
                    params = {"offset": offset, "timeout": 15}
                    resp = requests.get(url, params=params, timeout=20)
                    if resp.status_code == 200:
                        data = resp.json()
                        if data.get('ok'):
                            for update in data.get('result', []):
                                update_id = update.get('update_id')
                                offset = update_id + 1
                                try:
                                    cls.process_telegram_update(app, update)
                                except Exception as e:
                                    logger.error(f"[Telegram Polling] Update handling error: {e}")
                    time.sleep(0.5)
                except Exception:
                    time.sleep(4)

        thread = threading.Thread(target=_worker, daemon=True, name="HostelHiveTelegramPoller")
        thread.start()

# Module-level polling guard
_polling_started = False

# Alias for clean semantic imports across the codebase
TelegramService = SmsService
