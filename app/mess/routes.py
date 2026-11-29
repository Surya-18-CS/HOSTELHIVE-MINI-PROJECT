import json
from datetime import datetime, timedelta, date
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.models import MessMenu, MessMenuItem, MessMenuHistory, MessFeedback, MessFeedbackAiReport, Hostel
from app.extensions import db
from app.services.mess_feedback_ai import MessFeedbackAiService
from app.services.audit_service import AuditService
from app.services.notification_service import NotificationService

mess_bp = Blueprint('mess', __name__)

DAYS_OF_WEEK = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
MEAL_TYPES = ['Breakfast', 'Lunch', 'Evening Snacks', 'Dinner']

@mess_bp.route('/student')
@login_required
@role_required('student')
def student_menu():
    student = current_user.student_profile
    selected_day = request.args.get('day', datetime.now().strftime('%A'))
    if selected_day not in DAYS_OF_WEEK:
        selected_day = 'Monday'
        
    menu = MessMenu.query.filter_by(is_published=True).order_by(MessMenu.week_start_date.desc()).first()
    meals = []
    if menu:
        meals = MessMenuItem.query.filter_by(menu_id=menu.id, day_of_week=selected_day).all()
        
    # Student's past feedback
    past_feedbacks = MessFeedback.query.filter_by(student_id=student.id).order_by(MessFeedback.created_at.desc()).limit(10).all()
    
    return render_template(
        'student/mess.html',
        student=student,
        menu=menu,
        selected_day=selected_day,
        days_of_week=DAYS_OF_WEEK,
        meals=meals,
        past_feedbacks=past_feedbacks
    )

@mess_bp.route('/student/feedback', methods=['POST'])
@login_required
@role_required('student')
def submit_feedback():
    student = current_user.student_profile
    meal_type = request.form.get('meal_type', 'Lunch')
    rating = int(request.form.get('rating', 5))
    category = request.form.get('category', 'taste')
    comments = request.form.get('comments', '').strip()
    meal_date_str = request.form.get('meal_date', datetime.utcnow().strftime('%Y-%m-%d'))
    
    try:
        meal_date = datetime.strptime(meal_date_str, '%Y-%m-%d').date()
    except Exception:
        meal_date = datetime.utcnow().date()
        
    # Check duplicate submission for same meal on same day
    existing = MessFeedback.query.filter_by(
        student_id=student.id,
        meal_date=meal_date,
        meal_type=meal_type
    ).first()
    
    if existing:
        flash(f'You have already submitted ratings for {meal_type} on {meal_date}.', 'warning')
        return redirect(url_for('mess.student_menu'))
        
    feedback = MessFeedback(
        student_id=student.id,
        hostel_id=student.hostel_id,
        meal_date=meal_date,
        meal_type=meal_type,
        rating=rating,
        category=category,
        comments=comments
    )
    db.session.add(feedback)
    db.session.commit()
    
    AuditService.log_action(current_user.id, 'Submitted Food Feedback', 'Mess', record_id=str(feedback.id))
    flash('Food feedback submitted successfully! The mess committee reviews all student insights.', 'success')
    return redirect(url_for('mess.student_menu'))

# ==============================================================================
# WARDEN MESS ROUTES
# ==============================================================================

@mess_bp.route('/warden')
@login_required
@role_required('warden')
def warden_menu():
    selected_day = request.args.get('day', 'Monday')
    menu = MessMenu.query.order_by(MessMenu.week_start_date.desc()).first()
    meals = []
    if menu:
        meals = MessMenuItem.query.filter_by(menu_id=menu.id, day_of_week=selected_day).all()
        
    # Feedback Summary
    recent_feedbacks = MessFeedback.query.order_by(MessFeedback.created_at.desc()).limit(15).all()
    ai_reports = MessFeedbackAiReport.query.order_by(MessFeedbackAiReport.created_at.desc()).limit(5).all()
    
    return render_template(
        'warden/mess.html',
        menu=menu,
        selected_day=selected_day,
        days_of_week=DAYS_OF_WEEK,
        meals=meals,
        recent_feedbacks=recent_feedbacks,
        ai_reports=ai_reports
    )

@mess_bp.route('/warden/meal/<int:meal_id>/edit', methods=['POST'])
@login_required
@role_required('warden')
def edit_meal_item(meal_id):
    meal = MessMenuItem.query.get_or_404(meal_id)
    new_items = request.form.get('items_text', '').strip()
    new_timing = request.form.get('timing_text', '').strip()
    notes = request.form.get('notes', '').strip()
    is_special = bool(request.form.get('is_special'))
    
    if not new_items:
        flash('Menu items text cannot be blank.', 'danger')
        return redirect(url_for('mess.warden_menu', day=meal.day_of_week))
        
    old_text = meal.items_text
    meal.items_text = new_items
    meal.timing_text = new_timing
    meal.notes = notes
    meal.is_special = is_special
    
    # Audit history
    history = MessMenuHistory(
        menu_id=meal.menu_id,
        changed_by_warden_id=current_user.id,
        change_description=f"Updated {meal.day_of_week} {meal.meal_type} items.",
        previous_data_json=json.dumps({'items': old_text})
    )
    db.session.add(history)
    db.session.commit()
    
    AuditService.log_action(current_user.id, f"Edited Mess Menu: {meal.day_of_week} {meal.meal_type}", 'Mess', previous_value=old_text, new_value=new_items)
    flash(f"{meal.day_of_week} {meal.meal_type} menu updated successfully! Immediately active on student dashboard.", 'success')
    return redirect(url_for('mess.warden_menu', day=meal.day_of_week))

@mess_bp.route('/warden/generate-ai-report', methods=['POST'])
@login_required
@role_required('warden')
def generate_ai_report():
    period_type = request.form.get('period_type', 'weekly')
    days = 7 if period_type == 'weekly' else (30 if period_type == 'monthly' else 1)
    
    end_date = datetime.utcnow().date()
    start_date = end_date - timedelta(days=days)
    
    report, err = MessFeedbackAiService.generate_feedback_report(
        start_date=start_date,
        end_date=end_date,
        period_type=period_type,
        warden_user_id=current_user.id
    )
    
    if err:
        flash(err, 'warning')
    else:
        AuditService.log_action(current_user.id, 'Generated Mess Feedback AI Report', 'Mess Analytics', record_id=str(report.id))
        flash(f'AI Mess Quality Report generated successfully! Analyzed {report.total_feedbacks_analyzed} student reviews.', 'success')
        
    return redirect(url_for('mess.warden_menu'))
