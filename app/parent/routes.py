import os
import re
from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, session, abort, jsonify
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.parent import parent_bp
from app.models import (
    ParentContact, StudentProfile, StudentMovement,
    Complaint, MessMenu, MessMenuItem, Announcement, MovementNotificationLog
)
from app.extensions import db
from app.services.sms_service import TelegramService
from app.services.audit_service import AuditService

def get_parent_context():
    """Helper to retrieve authenticated parent's contact, student, and hostel."""
    contact = getattr(current_user, 'parent_contact', None)
    if not contact:
        contact_id = session.get('parent_contact_id')
        if contact_id:
            contact = ParentContact.query.get(contact_id)
            
    if not contact:
        # Fallback query by phone or user_id
        contact = ParentContact.query.filter_by(user_id=current_user.id).first()

    if not contact:
        flash("Parent session expired or unlinked. Please sign in again.", "warning")
        return None, None, None

    student = contact.student
    if not student:
        flash("No active student record is linked with this parent account.", "danger")
        return None, None, None

    hostel = student.hostel
    return contact, student, hostel

@parent_bp.context_processor
def inject_parent_telegram():
    try:
        from app.services.sms_service import TelegramService
        contact = getattr(current_user, 'parent_contact', None)
        if not contact and current_user.is_authenticated:
            contact = ParentContact.query.filter_by(user_id=current_user.id).first()
        if contact and contact.student:
            return {
                'telegram_auto_link': TelegramService.get_auto_link(contact.student)
            }
    except Exception:
        pass
    return {'telegram_auto_link': 'https://t.me/MyHostelHive_bot'}

@parent_bp.route('/telegram-setup', methods=['GET', 'POST'])
@login_required
@role_required('parent')
def telegram_setup():
    """Compulsory first-time Telegram bot activation gate before entering the Parent Portal."""
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return redirect(url_for('auth.parent_login'))

    if not (getattr(contact, 'telegram_setup_required', False) and not (contact.telegram_chat_id or '').strip()):
        flash('Telegram setup is complete. Welcome to the Parent Portal!', 'success')
        return redirect(url_for('parent.dashboard'))

    submitted_chat_id = ''
    if request.method == 'POST':
        submitted_chat_id = request.form.get('telegram_chat_id', '').strip()
        ok, detail = TelegramService.verify_and_activate_parent_chat(submitted_chat_id, student, contact)
        if ok:
            contact.telegram_chat_id = submitted_chat_id
            contact.telegram_setup_required = False
            contact.is_verified = True
            db.session.commit()
            try:
                AuditService.log_action(
                    current_user.id,
                    f"Parent Telegram Bot Activated ({submitted_chat_id})",
                    "Authentication",
                    record_id=str(student.id)
                )
            except Exception:
                pass
            flash(f'Telegram Bot activated successfully! Welcome to the Parent Portal, {contact.parent_name}.', 'success')
            return redirect(url_for('parent.dashboard'))
        else:
            flash(detail, 'danger')

    bot_username = os.getenv('TELEGRAM_BOT_USERNAME', 'MyHostelHive_bot')
    telegram_auto_link = TelegramService.get_auto_link(student)
    return render_template(
        'parent/telegram_setup.html',
        contact=contact,
        student=student,
        hostel=hostel,
        telegram_auto_link=telegram_auto_link,
        bot_username=bot_username,
        submitted_chat_id=submitted_chat_id
    )


@parent_bp.route('/telegram-setup/status')
@login_required
@role_required('parent')
def telegram_setup_status():
    """Live JSON endpoint polled by the mandatory setup page to detect 1-Tap Telegram activation."""
    db.session.expire_all()
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return jsonify({'active': False, 'error': 'unlinked'}), 401

    chat_id = (contact.telegram_chat_id or '').strip()
    is_active = bool(chat_id) or not bool(getattr(contact, 'telegram_setup_required', False))
    masked_chat = f"***{chat_id[-4:]}" if len(chat_id) > 4 else chat_id
    return jsonify({
        'active': is_active,
        'masked_chat': masked_chat if is_active else None,
        'redirect_url': url_for('parent.dashboard')
    })


@parent_bp.route('/dashboard')
@login_required
@role_required('parent')
def dashboard():
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return redirect(url_for('auth.parent_login'))

    # Active Movement
    active_movement = StudentMovement.query.filter_by(
        student_id=student.id,
        is_active=True
    ).order_by(StudentMovement.actual_exit_at.desc()).first()

    # Metrics
    total_outings = StudentMovement.query.filter_by(student_id=student.id).count()
    total_complaints = Complaint.query.filter_by(student_id=student.id).count()
    pending_complaints = Complaint.query.filter(
        Complaint.student_id == student.id,
        Complaint.status.notin_(['Resolved', 'Verified'])
    ).count()
    resolved_complaints = Complaint.query.filter(
        Complaint.student_id == student.id,
        Complaint.status.in_(['Resolved', 'Verified'])
    ).count()

    # Previews
    recent_movements = StudentMovement.query.filter_by(student_id=student.id).order_by(
        StudentMovement.actual_exit_at.desc()
    ).limit(3).all()

    today_weekday = datetime.now().strftime('%A')
    menu = MessMenu.query.filter_by(is_published=True).order_by(MessMenu.week_start_date.desc()).first()
    if not menu:
        menu = MessMenu.query.order_by(MessMenu.week_start_date.desc()).first()
        
    today_meals = []
    if menu:
        today_meals = MessMenuItem.query.filter_by(menu_id=menu.id, day_of_week=today_weekday).all()
    if not today_meals:
        today_meals = MessMenuItem.query.filter_by(day_of_week=today_weekday).all()

    recent_complaints = Complaint.query.filter_by(student_id=student.id).order_by(
        Complaint.created_at.desc()
    ).limit(3).all()

    recent_announcements = Announcement.query.filter(
        Announcement.is_active == True,
        (Announcement.hostel_id == None) | (Announcement.hostel_id == student.hostel_id)
    ).order_by(Announcement.publication_date.desc()).limit(3).all()

    from app.services.sms_service import TelegramService
    telegram_auto_link = TelegramService.get_auto_link(student)

    return render_template(
        'parent/dashboard.html',
        contact=contact,
        student=student,
        hostel=hostel,
        active_movement=active_movement,
        total_outings=total_outings,
        total_complaints=total_complaints,
        pending_complaints=pending_complaints,
        resolved_complaints=resolved_complaints,
        recent_movements=recent_movements,
        today_weekday=today_weekday,
        today_meals=today_meals,
        recent_complaints=recent_complaints,
        recent_announcements=recent_announcements,
        telegram_auto_link=telegram_auto_link
    )

@parent_bp.route('/movements')
@login_required
@role_required('parent')
def movements():
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return redirect(url_for('auth.parent_login'))

    active_movement = StudentMovement.query.filter_by(
        student_id=student.id,
        is_active=True
    ).order_by(StudentMovement.actual_exit_at.desc()).first()

    movements_list = StudentMovement.query.filter_by(student_id=student.id).order_by(
        StudentMovement.actual_exit_at.desc()
    ).all()

    sms_logs = MovementNotificationLog.query.join(StudentMovement).filter(
        StudentMovement.student_id == student.id
    ).order_by(MovementNotificationLog.sent_at.desc()).limit(20).all()

    from app.services.sms_service import TelegramService
    telegram_auto_link = TelegramService.get_auto_link(student)

    return render_template(
        'parent/movements.html',
        contact=contact,
        student=student,
        hostel=hostel,
        active_movement=active_movement,
        movements=movements_list,
        sms_logs=sms_logs,
        telegram_auto_link=telegram_auto_link
    )

@parent_bp.route('/update-telegram', methods=['POST'])
@login_required
@role_required('parent')
def update_telegram():
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return redirect(url_for('auth.parent_login'))

    new_chat_id = request.form.get('telegram_chat_id', '').strip()
    if not new_chat_id:
        flash('Please enter a valid Telegram Chat ID.', 'warning')
        return redirect(url_for('parent.movements'))

    ok, detail = TelegramService.verify_and_activate_parent_chat(new_chat_id, student, contact)
    if ok:
        contact.telegram_chat_id = new_chat_id
        contact.is_verified = True
        db.session.commit()
        flash(f'Telegram alert target verified and updated to {new_chat_id}!', 'success')
    else:
        flash(detail, 'danger')
    return redirect(url_for('parent.movements'))

@parent_bp.route('/mess')
@login_required
@role_required('parent')
def mess():
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return redirect(url_for('auth.parent_login'))

    days_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    today_weekday = datetime.now().strftime('%A')
    selected_day = request.args.get('day', today_weekday)
    if selected_day not in days_of_week:
        selected_day = today_weekday

    menu = MessMenu.query.filter_by(is_published=True).order_by(MessMenu.week_start_date.desc()).first()
    if not menu:
        menu = MessMenu.query.order_by(MessMenu.week_start_date.desc()).first()

    meals = []
    if menu:
        meals = MessMenuItem.query.filter_by(menu_id=menu.id, day_of_week=selected_day).all()
    if not meals:
        meals = MessMenuItem.query.filter_by(day_of_week=selected_day).all()

    today_meals = []
    if menu:
        today_meals = MessMenuItem.query.filter_by(menu_id=menu.id, day_of_week=today_weekday).all()
    if not today_meals:
        today_meals = MessMenuItem.query.filter_by(day_of_week=today_weekday).all()

    return render_template(
        'parent/mess.html',
        contact=contact,
        student=student,
        hostel=hostel,
        menu=menu,
        days_of_week=days_of_week,
        selected_day=selected_day,
        today_weekday=today_weekday,
        meals=meals,
        today_meals=today_meals
    )

@parent_bp.route('/complaints')
@login_required
@role_required('parent')
def complaints():
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return redirect(url_for('auth.parent_login'))

    # Strictly limit to this student only (by his son only)
    complaints_list = Complaint.query.filter_by(student_id=student.id).order_by(
        Complaint.created_at.desc()
    ).all()

    return render_template(
        'parent/complaints.html',
        contact=contact,
        student=student,
        hostel=hostel,
        complaints=complaints_list
    )

@parent_bp.route('/complaints/<int:complaint_id>')
@login_required
@role_required('parent')
def complaint_detail(complaint_id):
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return redirect(url_for('auth.parent_login'))

    complaint = Complaint.query.get_or_404(complaint_id)
    # Strictly verify ownership
    if complaint.student_id != student.id:
        flash("Unauthorized access: You can only inspect complaints submitted by your own child.", "danger")
        return redirect(url_for('parent.complaints'))

    return render_template(
        'parent/complaint_detail.html',
        contact=contact,
        student=student,
        hostel=hostel,
        complaint=complaint
    )

@parent_bp.route('/announcements')
@login_required
@role_required('parent')
def announcements():
    contact, student, hostel = get_parent_context()
    if not contact or not student:
        return redirect(url_for('auth.parent_login'))

    announcements_list = Announcement.query.filter(
        Announcement.is_active == True,
        (Announcement.hostel_id == None) | (Announcement.hostel_id == student.hostel_id)
    ).order_by(Announcement.publication_date.desc()).all()

    return render_template(
        'parent/announcements.html',
        contact=contact,
        student=student,
        hostel=hostel,
        announcements=announcements_list
    )
