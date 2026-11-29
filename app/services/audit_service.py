from flask import request
from app.models import AuditLog
from app.extensions import db

class AuditService:
    """Records security and administrative audit events."""
    
    @classmethod
    def log_action(cls, user_id, action, module, record_id=None, previous_value=None, new_value=None, ip_address=None):
        try:
            ip = ip_address or (request.remote_addr if request else '127.0.0.1')
        except Exception:
            ip = ip_address or '127.0.0.1'
            
        entry = AuditLog(
            user_id=user_id,
            action=action,
            module=module,
            record_id=str(record_id) if record_id else None,
            previous_value=str(previous_value)[:500] if previous_value else None,
            new_value=str(new_value)[:500] if new_value else None,
            ip_address=ip
        )
        db.session.add(entry)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
        return entry
