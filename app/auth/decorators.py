from functools import wraps
from flask import abort, redirect, url_for, flash, request, session
from flask_login import current_user
from app.models import ParentContact

def role_required(*allowed_roles):
    """Decorator ensuring current authenticated user possesses one of the allowed roles."""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated:
                if 'founder' in allowed_roles or 'superadmin' in allowed_roles:
                    flash('Authentication required for Founder Command Center.', 'warning')
                    return redirect(url_for('founder.login'))
                elif 'parent' in allowed_roles:
                    flash('Please log in with your parent credentials to access this portal.', 'warning')
                    return redirect(url_for('auth.parent_login'))
                flash('Please log in to access this portal.', 'warning')
                return redirect(url_for('auth.student_login'))
                
            if current_user.role not in allowed_roles:
                flash('Access denied: Unauthorized role for this resource.', 'danger')
                if current_user.role in ['founder', 'superadmin']:
                    return redirect(url_for('founder.dashboard'))
                elif current_user.role == 'student':
                    return redirect(url_for('student.dashboard'))
                elif current_user.role == 'warden':
                    return redirect(url_for('warden.dashboard'))
                elif current_user.role == 'employee':
                    return redirect(url_for('employee.dashboard'))
                elif current_user.role == 'parent':
                    return redirect(url_for('parent.dashboard'))
                return redirect(url_for('landing.index'))
                
            # If student, check approval status
            if current_user.role == 'student':
                profile = current_user.student_profile
                if not profile or profile.approval_status != 'approved':
                    flash('Your student account registration is currently pending warden verification.', 'info')
                    return redirect(url_for('auth.registration_status'))

            # If parent, enforce mandatory Telegram bot activation once for newly registered accounts
            if current_user.role == 'parent' and request.endpoint not in (
                'parent.telegram_setup',
                'parent.telegram_setup_status',
            ):
                contact = getattr(current_user, 'parent_contact', None)
                if not contact:
                    contact_id = session.get('parent_contact_id')
                    if contact_id:
                        contact = ParentContact.query.get(contact_id)
                if not contact:
                    contact = ParentContact.query.filter_by(user_id=current_user.id).first()

                if contact and getattr(contact, 'telegram_setup_required', False) and not (contact.telegram_chat_id or '').strip():
                    flash(
                        'Mandatory Setup Required: Please activate your HostelHive Telegram Alert Bot before entering the Parent Portal.',
                        'warning',
                    )
                    return redirect(url_for('parent.telegram_setup'))
                    
            return f(*args, **kwargs)
        return decorated_function
    return decorator
