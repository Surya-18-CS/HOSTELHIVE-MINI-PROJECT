import os
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.models import LostFoundItem, LostFoundMatch, LostFoundAiAnalysis
from app.extensions import db
from app.services.lost_found_ai import LostFoundAiService
from app.services.notification_service import NotificationService
from app.services.audit_service import AuditService

lost_found_bp = Blueprint('lost_found', __name__)

CATEGORIES = [
    'Mobile Phones', 'Wallets', 'Keys', 'Watches', 'Books', 
    'ID Cards', 'Bags', 'Electronics', 'Clothing', 'Other'
]

@lost_found_bp.route('/')
@login_required
def index():
    # Public catalog for authenticated students/wardens
    lost_items = LostFoundItem.query.filter_by(report_type='lost').order_by(LostFoundItem.created_at.desc()).all()
    found_items = LostFoundItem.query.filter_by(report_type='found').order_by(LostFoundItem.created_at.desc()).all()
    
    # Matches related to current user
    user_matches = []
    if current_user.role == 'student':
        stu_id = current_user.student_profile.id
        my_item_ids = [item.id for item in current_user.student_profile.lost_found_items]
        if my_item_ids:
            user_matches = LostFoundMatch.query.filter(
                (LostFoundMatch.lost_item_id.in_(my_item_ids)) |
                (LostFoundMatch.found_item_id.in_(my_item_ids))
            ).all()
    elif current_user.role == 'warden':
        user_matches = LostFoundMatch.query.order_by(LostFoundMatch.created_at.desc()).limit(20).all()
        
    return render_template(
        'lost_found/index.html',
        lost_items=lost_items,
        found_items=found_items,
        user_matches=user_matches,
        categories=CATEGORIES
    )

@lost_found_bp.route('/report', methods=['GET', 'POST'])
@login_required
def report_item():
    if current_user.role != 'student':
        flash('Only registered students can report lost or found belongings.', 'warning')
        return redirect(url_for('lost_found.index'))
        
    student = current_user.student_profile
    
    if request.method == 'POST':
        report_type = request.form.get('report_type', 'lost') # 'lost' or 'found'
        item_name = request.form.get('item_name', '').strip()
        category = request.form.get('category', 'Other')
        description = request.form.get('description', '').strip()
        location = request.form.get('location', '').strip()
        event_date_str = request.form.get('event_date', datetime.utcnow().strftime('%Y-%m-%d'))
        color = request.form.get('color', '').strip()
        brand = request.form.get('brand', '').strip()
        distinguishing_marks = request.form.get('distinguishing_marks', '').strip()
        
        if not item_name or not description or not location:
            flash('Item Name, Description, and Location are mandatory.', 'danger')
            return render_template('lost_found/report.html', categories=CATEGORIES)
            
        try:
            event_date = datetime.strptime(event_date_str, '%Y-%m-%d').date()
        except Exception:
            event_date = datetime.utcnow().date()
            
        # Photo upload (strict extension & image integrity verification)
        image_url = None
        saved_file_path = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename != '':
                try:
                    from app.services.security_service import save_verified_upload
                    saved_file_path, image_url = save_verified_upload(file, 'lf', current_app.config['UPLOAD_FOLDER'])
                except ValueError as err:
                    flash(str(err), 'danger')
                    return render_template('lost_found/report.html', categories=CATEGORIES)
                
        item = LostFoundItem(
            report_type=report_type,
            student_id=student.id,
            item_name=item_name,
            category=category,
            description=description,
            image_url=image_url,
            location=location,
            event_date=event_date,
            color=color,
            brand=brand,
            distinguishing_marks=distinguishing_marks,
            status='open'
        )
        db.session.add(item)
        db.session.flush()
        
        # 1. AI Vision Analysis
        LostFoundAiService.analyze_item(item, image_path=saved_file_path, user_id=current_user.id)
        
        # 2. AI Cross-Matching
        matches = LostFoundAiService.match_item_against_catalog(item)
        
        if matches:
            flash(f"Item reported! AI Match Engine identified {len(matches)} potential matching item(s)!", 'info')
        else:
            flash(f"{report_type.capitalize()} item reported successfully. Our AI system will scan future submissions for matches.", 'success')
            
        AuditService.log_action(current_user.id, f"Reported {report_type.capitalize()} Item", 'Lost & Found', record_id=str(item.id))
        return redirect(url_for('lost_found.index'))
        
    return render_template('lost_found/report.html', categories=CATEGORIES)

@lost_found_bp.route('/match/<int:match_id>/verify', methods=['POST'])
@login_required
@role_required('warden')
def verify_match(match_id):
    match = LostFoundMatch.query.get_or_404(match_id)
    action = request.form.get('action') # 'verify', 'reject', 'hand_over'
    
    if action == 'verify':
        match.status = 'verified'
        match.verified_by_warden_id = current_user.id
        flash('Match verified by administration! Students notified to arrange pickup at warden office.', 'success')
    elif action == 'reject':
        match.status = 'rejected'
        flash('Match dismissed as non-identical.', 'info')
    elif action == 'hand_over':
        match.status = 'handed_over'
        match.lost_item.status = 'returned'
        match.found_item.status = 'returned'
        flash('Item successfully marked as Returned to owner!', 'success')
        
    db.session.commit()
    AuditService.log_action(current_user.id, f"Lost & Found Match Status -> {match.status}", 'Lost & Found', record_id=str(match.id))
    return redirect(url_for('lost_found.index'))
