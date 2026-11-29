from app.models import Notification, User
from app.extensions import db

class NotificationService:
    """Dispatches in-app notifications to users across the platform."""
    
    @classmethod
    def send_notification(cls, user_id, title, message, notification_type='general', link_url=''):
        notification = Notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
            link_url=link_url
        )
        db.session.add(notification)
        try:
            db.session.commit()
        except Exception:
            db.session.rollback()
        return notification
        
    @classmethod
    def notify_wardens(cls, title, message, notification_type='general', link_url=''):
        """Broadcasts notification to all active wardens."""
        wardens = User.query.filter_by(role='warden', is_active_account=True).all()
        for w in wardens:
            cls.send_notification(w.id, title, message, notification_type, link_url)
