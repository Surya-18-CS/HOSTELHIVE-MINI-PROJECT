import os
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.models import User, EmployeeProfile, Task, TaskUpdate, Complaint, ComplaintStatusHistory, Announcement
from app.extensions import db
from app.services.audit_service import AuditService
from app.services.notification_service import NotificationService

employee_bp = Blueprint('employee', __name__)

@employee_bp.route('/dashboard')
@login_required
@role_required('employee')
def dashboard():
    emp = current_user.employee_profile
    if not emp:
        flash('Employee profile not linked.', 'danger')
        return redirect(url_for('landing.index'))
        
    tasks = Task.query.filter_by(employee_id=emp.id).order_by(Task.created_at.desc()).all()
    
    pending_tasks = [t for t in tasks if t.status in ['Assigned', 'Accepted', 'In Progress']]
    completed_tasks = [t for t in tasks if t.status in ['Completed', 'Verified']]
    urgent_tasks = [t for t in pending_tasks if t.priority == 'Highest Priority']
    
    # Active announcements for technician's assigned hostel or campus-wide
    announcements = Announcement.query.filter(
        Announcement.is_active == True,
        (Announcement.hostel_id.is_(None)) | (Announcement.hostel_id == emp.assigned_hostel_id)
    ).order_by(Announcement.publication_date.desc()).limit(5).all()
    
    return render_template(
        'employee/dashboard.html',
        employee=emp,
        tasks=tasks,
        pending_tasks=pending_tasks,
        completed_tasks=completed_tasks,
        urgent_tasks=urgent_tasks,
        announcements=announcements
    )

@employee_bp.route('/task/<int:task_id>/update', methods=['POST'])
@login_required
@role_required('employee')
def update_task(task_id):
    emp = current_user.employee_profile
    task = Task.query.get_or_404(task_id)
    
    if task.employee_id != emp.id:
        flash('Unauthorized: This task is not assigned to you.', 'danger')
        return redirect(url_for('employee.dashboard'))
        
    new_status = request.form.get('status') # 'Accepted', 'In Progress', 'Completed'
    remarks = request.form.get('remarks', '').strip()
    
    image_url = None
    if 'completion_photo' in request.files:
        file = request.files['completion_photo']
        if file and file.filename != '':
            try:
                from app.services.security_service import save_verified_upload
                _, image_url = save_verified_upload(file, f"task_{task.id}", current_app.config['UPLOAD_FOLDER'])
                task.completion_image_url = image_url
            except ValueError as err:
                flash(str(err), 'danger')
                return redirect(url_for('employee.dashboard'))
            
    if new_status in ['Accepted', 'In Progress', 'Completed']:
        task.status = new_status
        if remarks:
            task.completion_remarks = remarks
        if new_status == 'Completed':
            task.completed_at = datetime.utcnow()
            
        # Log update
        update_entry = TaskUpdate(
            task_id=task.id,
            updated_by_user_id=current_user.id,
            status=new_status,
            remarks=remarks,
            image_url=image_url
        )
        db.session.add(update_entry)
        
        # If task is linked to a complaint, keep complaint status in sync
        if task.related_complaint:
            cmp = task.related_complaint
            old_cmp_status = cmp.status
            if new_status == 'In Progress':
                cmp.status = 'In Progress'
            elif new_status == 'Completed':
                # Employee marks work as Done -> Status becomes 'Work Completed'
                # Officially, the complaint will be resolved by the Warden only
                cmp.status = 'Work Completed'
                cmp.resolution_remarks = remarks or 'Work completed on site by technician.'
                if image_url:
                    cmp.resolution_image_url = image_url
                    
                # Notify Chief Warden
                try:
                    wardens = User.query.filter_by(role='warden').all()
                    for w in wardens:
                        NotificationService.send_notification(
                            user_id=w.id,
                            title="Technician Work Done",
                            message=f"{emp.full_name} completed work on {cmp.complaint_code} ({cmp.title}). Awaiting your official resolution.",
                            notification_type='complaint',
                            link_url=url_for('warden.dashboard')
                        )
                except Exception:
                    pass
                    
            history = ComplaintStatusHistory(
                complaint_id=cmp.id,
                old_status=old_cmp_status,
                new_status=cmp.status,
                updated_by_user_id=current_user.id,
                remarks=f"Technician {emp.full_name} updated status to {new_status}. {remarks}"
            )
            db.session.add(history)
            
        db.session.commit()
        AuditService.log_action(current_user.id, f"Updated Task {task.task_code} to {new_status}", 'Tasks', record_id=task.task_code)
        if new_status == 'Completed':
            flash(f"Work on Task {task.task_code} marked as Done! Submitted to Warden for official resolution.", 'success')
        else:
            flash(f"Task {task.task_code} updated to '{new_status}'.", 'success')
        
    return redirect(url_for('employee.dashboard'))
