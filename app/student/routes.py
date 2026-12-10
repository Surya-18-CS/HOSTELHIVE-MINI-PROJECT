import re
import secrets
from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, session
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.models import (
    User, StudentProfile, Hostel, Branch, ParentContact, Complaint, 
    StudentMovement, MessMenu, MessMenuItem, StaffContact, Announcement, Notification,
    MovementNotificationLog
)
from app.extensions import db
from app.services.sms_service import SmsService
from app.services.notification_service import NotificationService
from app.services.audit_service import AuditService

student_bp = Blueprint('student', __name__)

@student_bp.route('/dashboard')
@login_required
@role_required('student')
def dashboard():
    student = current_user.student_profile
    
    # Active outing
    active_movement = StudentMovement.query.filter_by(
        student_id=student.id,
        is_active=True
    ).order_by(StudentMovement.actual_exit_at.desc()).first()
    
    # Complaint stats
    total_complaints = Complaint.query.filter_by(student_id=student.id).count()
    pending_complaints = Complaint.query.filter_by(student_id=student.id).filter(Complaint.status.in_(['Submitted', 'Pending', 'Assigned', 'In Progress'])).count()
    resolved_complaints = Complaint.query.filter_by(student_id=student.id, status='Resolved').count()
    
    # Recent complaints
    recent_complaints = Complaint.query.filter_by(student_id=student.id).order_by(Complaint.created_at.desc()).limit(5).all()
    
    # Today's mess menu
    today_weekday = datetime.now().strftime('%A')
    today_meals = MessMenuItem.query.join(MessMenu).filter(
        MessMenu.is_published == True,
        MessMenuItem.day_of_week == today_weekday
    ).all()
    
    # Recent announcements
    announcements = Announcement.query.filter(
        Announcement.is_active == True,
        (Announcement.hostel_id == None) | (Announcement.hostel_id == student.hostel_id)
    ).order_by(Announcement.created_at.desc()).limit(4).all()
    
    # Unread notifications count
    unread_notifications = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
    
    # Registered parent contact
    parent = ParentContact.query.filter_by(student_id=student.id).first()
    
    now = datetime.now()
    today_date = now.strftime('%Y-%m-%d')
    now_time = now.strftime('%H:%M')
    default_return_dt = now + timedelta(hours=2)
    default_return_date = default_return_dt.strftime('%Y-%m-%d')
    default_return_time = default_return_dt.strftime('%H:%M')
    
    # Last completed movement for display when inside
    last_completed_movement = StudentMovement.query.filter_by(
        student_id=student.id,
        is_active=False
    ).order_by(StudentMovement.actual_return_at.desc()).first()
    
    # Recent Dispatched SMS popup indicator
    recent_sms_id = session.pop('recent_sms_id', None)
    recent_sms = MovementNotificationLog.query.get(recent_sms_id) if recent_sms_id else None

    # Telegram 1-Tap Auto Link and WhatsApp share URL
    telegram_auto_link = SmsService.get_auto_link(student)
    whatsapp_share_url = SmsService.get_whatsapp_share_url(student)

    return render_template(
        'student/dashboard.html',
        student=student,
        active_movement=active_movement,
        last_completed_movement=last_completed_movement,
        default_return_date=default_return_date,
        default_return_time=default_return_time,
        total_complaints=total_complaints,
        pending_complaints=pending_complaints,
        resolved_complaints=resolved_complaints,
        recent_complaints=recent_complaints,
        today_meals=today_meals,
        today_weekday=today_weekday,
        today_date=today_date,
        now_time=now_time,
        announcements=announcements,
        unread_notifications=unread_notifications,
        parent=parent,
        recent_sms=recent_sms,
        telegram_auto_link=telegram_auto_link,
        whatsapp_share_url=whatsapp_share_url
    )

def _parse_custom_datetime(date_str, time_str):
    """Parse YYYY-MM-DD and HH:MM strings into a naive local datetime."""
    return datetime.strptime(f"{date_str.strip()} {time_str.strip()}", "%Y-%m-%d %H:%M")


def _movement_redirect_target():
    """Return redirect target based on optional 'next' form parameter."""
    if request.form.get('next', '').strip() == 'movements':
        return redirect(url_for('student.movement_history'))
    return redirect(url_for('student.dashboard'))


@student_bp.route('/movement/going-out', methods=['POST'])
@login_required
@role_required('student')
def going_out():
    student = current_user.student_profile
    
    # Check if student is already outside
    if student.current_movement_status == 'OUTSIDE':
        flash('You already have an active outbound movement registered. Please tap "I\'M BACK" once you return.', 'warning')
        return _movement_redirect_target()
        
    destination = request.form.get('destination', '').strip()
    reason = request.form.get('reason', '').strip()
    departure_date = request.form.get('departure_date', '').strip()
    departure_time = request.form.get('departure_time', '').strip()
    expected_date = request.form.get('expected_return_date', '').strip()
    expected_time = request.form.get('expected_return_time', '').strip()
    
    if not destination or not reason or not expected_date or not expected_time:
        flash('Please provide all details: destination, reason, expected return date and time.', 'danger')
        return _movement_redirect_target()

    now = datetime.now()
    has_custom_departure = bool(departure_date or departure_time)
    if has_custom_departure:
        if not (departure_date and departure_time):
            flash('Please provide both departure date and departure time.', 'danger')
            return _movement_redirect_target()
        try:
            departure_datetime = _parse_custom_datetime(departure_date, departure_time)
        except ValueError:
            flash('Invalid departure date or time format. Please check the values.', 'danger')
            return _movement_redirect_target()
    else:
        departure_datetime = now

    try:
        expected_datetime = _parse_custom_datetime(expected_date, expected_time)
        # Allow 2-minute clock skew tolerance relative to the chosen departure timestamp
        if expected_datetime < (departure_datetime - timedelta(minutes=2)):
            flash(
                f'Expected return time ({expected_datetime.strftime("%I:%M %p, %d %b")}) must be after departure time ({departure_datetime.strftime("%I:%M %p, %d %b")}).',
                'warning',
            )
            return _movement_redirect_target()
    except ValueError:
        flash('Invalid return date or time format. Please check the date and time.', 'danger')
        return _movement_redirect_target()
        
    # Create movement record with chosen (or current) local exit timestamp
    movement = StudentMovement(
        student_id=student.id,
        hostel_id=student.hostel_id,
        destination=destination,
        reason=reason,
        expected_return_at=expected_datetime,
        actual_exit_at=departure_datetime,
        movement_type='regular_outing',
        approval_status='approved',
        is_active=True,
        is_overdue=False
    )
    db.session.add(movement)
    
    # Update student status
    student.current_movement_status = 'OUTSIDE'
    db.session.commit()
    
    # Audit log
    AuditService.log_action(current_user.id, 'Registered Outing (Going Out)', 'Movement', record_id=str(movement.id))
    
    # Automatic Parent Notification (Telegram Bot)
    parent_contact = ParentContact.query.filter_by(student_id=student.id).first()
    exit_formatted = departure_datetime.strftime("%I:%M %p, %d %b %Y")
    if parent_contact:
        try:
            sms_log = SmsService.send_exit_notification(movement, student, parent_contact)
            if sms_log:
                session['recent_sms_id'] = sms_log.id
        except Exception:
            pass
        target_desc = f"Telegram (@{parent_contact.telegram_chat_id})" if getattr(parent_contact, 'telegram_chat_id', None) else "Telegram Bot"
        flash(f'Outing registered! Gate exit recorded at {exit_formatted}. Parent alert dispatched via {target_desc}.', 'success')
    else:
        flash(f'Outing registered! Gate exit recorded at {exit_formatted}. (No parent contact configured in profile).', 'info')
        
    return _movement_redirect_target()

@student_bp.route('/movement/im-back', methods=['POST'])
@login_required
@role_required('student')
def im_back():
    student = current_user.student_profile
    
    # Find active outing
    movement = StudentMovement.query.filter_by(
        student_id=student.id,
        is_active=True
    ).order_by(StudentMovement.actual_exit_at.desc()).first()
    
    if not movement and student.current_movement_status != 'OUTSIDE':
        flash('No active outbound movement record found to close.', 'warning')
        return _movement_redirect_target()

    return_date = request.form.get('return_date', '').strip()
    return_time = request.form.get('return_time', '').strip()
    now = datetime.now()
    if return_date or return_time:
        if not (return_date and return_time):
            flash('Please provide both return date and return time.', 'danger')
            return _movement_redirect_target()
        try:
            return_datetime = _parse_custom_datetime(return_date, return_time)
        except ValueError:
            flash('Invalid return date or time format. Please check the values.', 'danger')
            return _movement_redirect_target()
    else:
        return_datetime = now

    if movement and movement.actual_exit_at and return_datetime < (movement.actual_exit_at - timedelta(minutes=2)):
        flash(
            f'Return time ({return_datetime.strftime("%I:%M %p, %d %b")}) cannot be earlier than your departure time ({movement.actual_exit_at.strftime("%I:%M %p, %d %b")}).',
            'warning',
        )
        return _movement_redirect_target()

    if movement:
        movement.actual_return_at = return_datetime
        movement.is_active = False
        movement.is_overdue = (return_datetime > movement.expected_return_at)
    
    student.current_movement_status = 'INSIDE'
    db.session.commit()
    
    rec_id = str(movement.id) if movement else str(student.id)
    AuditService.log_action(current_user.id, 'Recorded Return (I\'m Back)', 'Movement', record_id=rec_id)
    
    # Automatic Parent Return Notification (Telegram Bot)
    parent_contact = ParentContact.query.filter_by(student_id=student.id).first()
    return_formatted = return_datetime.strftime("%I:%M %p, %d %b %Y")
    if parent_contact and movement:
        try:
            sms_log = SmsService.send_return_notification(movement, student, parent_contact)
            if sms_log:
                session['recent_sms_id'] = sms_log.id
        except Exception:
            pass
        
    flash(f"Welcome back to {student.hostel.name} Hostel! Return safely recorded at {return_formatted}. Parent notified via Telegram.", 'success')
    return _movement_redirect_target()

@student_bp.route('/movements')
@login_required
@role_required('student')
def movement_history():
    student = current_user.student_profile
    movements = StudentMovement.query.filter_by(student_id=student.id).order_by(StudentMovement.actual_exit_at.desc()).all()
    active_movement = StudentMovement.query.filter_by(student_id=student.id, is_active=True).order_by(StudentMovement.actual_exit_at.desc()).first()
    parent = ParentContact.query.filter_by(student_id=student.id).first()
    now = datetime.now()
    default_return_dt = now + timedelta(hours=2)
    return render_template(
        'student/movements.html',
        student=student,
        movements=movements,
        active_movement=active_movement,
        parent=parent,
        today_date=now.strftime('%Y-%m-%d'),
        now_time=now.strftime('%H:%M'),
        default_return_date=default_return_dt.strftime('%Y-%m-%d'),
        default_return_time=default_return_dt.strftime('%H:%M'),
    )

@student_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@role_required('student')
def profile():
    student = current_user.student_profile
    parent = ParentContact.query.filter_by(student_id=student.id).first()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'update_student':
            phone = request.form.get('phone_number', '').strip()
            usn = request.form.get('usn', '').strip().upper()
            
            if phone and len(phone) >= 10:
                student.phone_number = phone
                
            # Allow student to add USN if not already set or update
            if usn:
                existing_usn = StudentProfile.query.filter(StudentProfile.usn == usn, StudentProfile.id != student.id).first()
                if existing_usn:
                    flash('This USN is already associated with another student account.', 'danger')
                    return redirect(url_for('student.profile'))
                student.usn = usn
                AuditService.log_action(current_user.id, 'Updated USN', 'Profile', new_value=usn)
                
            db.session.commit()
            flash('Personal profile information updated successfully.', 'success')
            return redirect(url_for('student.profile'))
            
        elif action == 'save_parent':
            parent_name = request.form.get('parent_name', '').strip()
            parent_phone = request.form.get('parent_phone', '').strip()
            telegram_chat_id = request.form.get('telegram_chat_id', '').strip()
            relationship = request.form.get('relationship', 'Father')
            emergency_contact = request.form.get('emergency_contact', '').strip()
            
            if not parent_name or not parent_phone or len(parent_phone) < 10:
                flash('Please provide parent name and valid 10-digit mobile number.', 'danger')
                return redirect(url_for('student.profile'))
                
            clean_digits = re.sub(r'\D', '', parent_phone)[-10:]
            if not parent:
                parent_email = f"parent_{student.id}_{clean_digits}@hostelhive.local"
                parent_user = User.query.filter_by(email=parent_email).first()
                if not parent_user:
                    parent_user = User(
                        email=parent_email,
                        role='parent',
                        is_active_account=True
                    )
                    parent_user.set_password(secrets.token_urlsafe(24))
                    db.session.add(parent_user)
                    db.session.flush()

                parent = ParentContact(
                    user_id=parent_user.id,
                    student_id=student.id,
                    parent_name=parent_name,
                    parent_phone=parent_phone,
                    telegram_chat_id=telegram_chat_id,
                    relationship=relationship,
                    emergency_contact=emergency_contact,
                    is_verified=False
                )
                db.session.add(parent)
                flash('Parent contact saved! Real-time Telegram movement alerts configured.', 'success')
            else:
                if not parent.user_id:
                    parent_email = f"parent_{student.id}_{clean_digits}@hostelhive.local"
                    parent_user = User.query.filter_by(email=parent_email).first()
                    if not parent_user:
                        parent_user = User(
                            email=parent_email,
                            role='parent',
                            is_active_account=True
                        )
                        parent_user.set_password(secrets.token_urlsafe(24))
                        db.session.add(parent_user)
                        db.session.flush()
                    parent.user_id = parent_user.id

                parent.parent_name = parent_name
                parent.parent_phone = parent_phone
                parent.telegram_chat_id = telegram_chat_id
                parent.relationship = relationship
                parent.emergency_contact = emergency_contact
                parent.is_verified = True
                flash('Parent contact and Telegram alerts updated successfully!', 'success')
                
            db.session.commit()
            AuditService.log_action(current_user.id, 'Updated Parent Contact', 'Parent Contact', record_id=str(parent.id))
            return redirect(url_for('student.profile'))
            
    telegram_auto_link = SmsService.get_auto_link(student)
    whatsapp_share_url = SmsService.get_whatsapp_share_url(student)
    return render_template('student/profile.html', student=student, parent=parent, telegram_auto_link=telegram_auto_link, whatsapp_share_url=whatsapp_share_url)

@student_bp.route('/contacts')
@login_required
@role_required('student')
def contacts():
    student = current_user.student_profile
    # Filter staff contacts by student's assigned hostel (Krishna, Tunga, Bhadra, Sharavathi)
    contacts_list = StaffContact.query.filter_by(
        hostel_id=student.hostel_id,
        is_active=True
    ).order_by(StaffContact.is_emergency.desc(), StaffContact.designation).all()
    
    # Campus emergency contacts
    emergency_contacts = StaffContact.query.filter_by(
        is_emergency=True,
        is_active=True
    ).all()
    
    return render_template(
        'student/contacts.html',
        student=student,
        contacts=contacts_list,
        emergency_contacts=emergency_contacts
    )

@student_bp.route('/announcements')
@login_required
@role_required('student')
def announcements():
    student = current_user.student_profile
    all_announcements = Announcement.query.filter(
        Announcement.is_active == True,
        (Announcement.hostel_id == None) | (Announcement.hostel_id == student.hostel_id)
    ).order_by(Announcement.publication_date.desc()).all()
    return render_template('student/announcements.html', student=student, announcements=all_announcements)

@student_bp.route('/notifications')
@login_required
def notifications():
    user_notifications = Notification.query.filter_by(user_id=current_user.id).order_by(Notification.created_at.desc()).all()
    # Mark all as read
    for n in user_notifications:
        n.is_read = True
    db.session.commit()
    return render_template('student/notifications.html', notifications=user_notifications)
