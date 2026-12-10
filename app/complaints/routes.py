import os
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.models import (
    Complaint, ComplaintStatusHistory, ComplaintDuplicateSuggestion, 
    ComplaintIncidentGroup, EmployeeProfile, Task, Hostel, StudentProfile
)
from app.extensions import db
from app.services.complaint_ai import ComplaintAiService
from app.services.fake_complaint_ai import FakeComplaintAiService
from app.services.duplicate_complaint_ai import DuplicateComplaintAiService
from app.services.employee_recommendation_ai import EmployeeRecommendationAiService
from app.services.notification_service import NotificationService
from app.services.audit_service import AuditService

complaints_bp = Blueprint('complaints', __name__)

DEFAULT_DEADLINES = {
    'Water Supply': 24,
    'Electricity': 24,
    'Plumbing': 24,
    'Cleanliness': 24,
    'Wi-Fi / Internet': 48,
    'Room Maintenance': 72,
    'Furniture': 72,
    'Other': 48
}

@complaints_bp.route('/student')
@login_required
@role_required('student')
def student_complaints():
    student = current_user.student_profile
    complaints = Complaint.query.filter_by(student_id=student.id).order_by(Complaint.created_at.desc()).all()
    for c in complaints:
        c.check_overdue()
    return render_template('student/complaints.html', student=student, complaints=complaints)

@complaints_bp.route('/student/submit', methods=['GET', 'POST'])
@login_required
@role_required('student')
def submit_complaint():
    student = current_user.student_profile
    categories = [
        'Water Supply', 'Electricity', 'Wi-Fi / Internet', 
        'Plumbing', 'Cleanliness', 'Room Maintenance', 'Furniture', 'Other'
    ]
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        room_number = request.form.get('room_number', student.room_number).strip().upper()
        
        if not title or not category or not description:
            flash('Please provide complaint title, category, and detailed description.', 'danger')
            return render_template('student/complaint_form.html', student=student, categories=categories)
            
        # Photo upload handling (strict extension & image integrity verification)
        image_url = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename != '':
                try:
                    from app.services.security_service import save_verified_upload
                    _, image_url = save_verified_upload(file, 'cmp', current_app.config['UPLOAD_FOLDER'])
                except ValueError as err:
                    flash(str(err), 'danger')
                    return render_template('student/complaint_form.html', student=student, categories=categories)
                
        # 1. AI Prioritization Analysis
        ai_priority, ai_reason, is_fallback = ComplaintAiService.prioritize_complaint(
            title=title,
            description=description,
            category=category,
            user_id=current_user.id
        )

        # 2. AI Authenticity & Fake Complaint Detection
        ai_authenticity, ai_auth_reason, auth_fallback = FakeComplaintAiService.analyze_authenticity(
            title=title,
            description=description,
            category=category,
            student=student,
            user_id=current_user.id
        )
        
        # Safe Complaint Code generation (collision-proof)
        last_cmp = db.session.query(db.func.max(Complaint.id)).scalar() or 0
        code = f"CMP-2026-{1001 + last_cmp}"
        while Complaint.query.filter_by(complaint_code=code).first() is not None:
            last_cmp += 1
            code = f"CMP-2026-{1001 + last_cmp}"
        
        # Calculate SLA deadline
        deadline_hrs = DEFAULT_DEADLINES.get(category, 48)
        deadline_time = datetime.utcnow() + timedelta(hours=deadline_hrs)
        
        # Initial Status & Verification Queue Routing
        if ai_authenticity in ['Potentially Suspicious', 'Needs Verification']:
            initial_status = 'Pending Warden Verification'
            initial_verif_status = 'Pending Verification'
        else:
            initial_status = 'Submitted'
            initial_verif_status = 'Approved'
            
        complaint = Complaint(
            complaint_code=code,
            student_id=student.id,
            hostel_id=student.hostel_id,
            room_number=room_number,
            category=category,
            title=title,
            description=description,
            image_url=image_url,
            ai_priority=ai_priority,
            ai_priority_reason=ai_reason,
            final_priority=ai_priority, # Warden can override later
            ai_authenticity=ai_authenticity,
            ai_authenticity_reason=ai_auth_reason,
            verification_status=initial_verif_status,
            status=initial_status,
            deadline_hours=deadline_hrs,
            deadline_at=deadline_time,
            is_overdue=False
        )
        db.session.add(complaint)
        db.session.flush()
        
        # Add Initial Status History
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status=None,
            new_status=initial_status,
            updated_by_user_id=current_user.id,
            remarks=f"Complaint lodged by resident. AI Priority: {ai_priority}. AI Authenticity: {ai_authenticity} ({ai_auth_reason})"
        )
        db.session.add(history)
        db.session.commit()
        
        # 3. AI Duplicate Detection Scanning
        duplicate_suggestions = DuplicateComplaintAiService.check_for_duplicates(complaint, user_id=current_user.id)
        
        # Notifications to Warden
        if initial_status == 'Pending Warden Verification':
            NotificationService.notify_wardens(
                title=f"Flagged Complaint: {ai_authenticity}",
                message=f"{complaint.title} ({code}) flagged for verification. Reason: {ai_auth_reason}",
                notification_type='complaint',
                link_url=url_for('complaints.warden_verification_queue')
            )
            
        if ai_priority in ['Highest Priority', 'High Priority']:
            NotificationService.notify_wardens(
                title=f"URGENT: {ai_priority} Complaint",
                message=f"{complaint.title} ({code}) in {student.hostel.name} Room {room_number}. AI Reason: {ai_reason}",
                notification_type='complaint',
                link_url=url_for('complaints.warden_complaint_detail', complaint_id=complaint.id)
            )
            
        if duplicate_suggestions:
            NotificationService.notify_wardens(
                title="AI Duplicate Complaint Cluster Detected",
                message=f"New complaint {code} matches {len(duplicate_suggestions)} existing issue(s) in {student.hostel.name}.",
                notification_type='complaint',
                link_url=url_for('complaints.warden_complaint_detail', complaint_id=complaint.id)
            )
            
        AuditService.log_action(current_user.id, 'Submitted Complaint', 'Complaints', record_id=code)
        
        if initial_status == 'Pending Warden Verification':
            flash(f"Complaint {code} submitted successfully! Triage priority: {ai_priority}. Scheduled for routine warden verification before staff dispatch.", 'info')
        else:
            flash(f"Complaint {code} submitted successfully! AI Triage Priority: {ai_priority}.", 'success')
            
        return redirect(url_for('complaints.student_complaints'))
        
    return render_template('student/complaint_form.html', student=student, categories=categories)

@complaints_bp.route('/student/<int:complaint_id>/rate', methods=['POST'])
@login_required
@role_required('student')
def rate_complaint(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    if complaint.student_id != current_user.student_profile.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('complaints.student_complaints'))
        
    rating = int(request.form.get('rating', 5))
    feedback = request.form.get('feedback', '').strip()
    
    complaint.student_rating = rating
    complaint.student_feedback = feedback
    db.session.commit()
    
    AuditService.log_action(current_user.id, 'Rated Complaint Resolution', 'Complaints', record_id=complaint.complaint_code)
    flash('Thank you for rating your service resolution!', 'success')
    return redirect(url_for('complaints.student_complaints'))

# ==============================================================================
# WARDEN COMPLAINT & VERIFICATION ROUTES
# ==============================================================================

@complaints_bp.route('/warden/verification-queue')
@login_required
@role_required('warden', 'founder', 'superadmin')
def warden_verification_queue():
    """Dedicated queue for AI-flagged complaints requiring human verification."""
    hostel_id = request.args.get('hostel')
    status_filter = request.args.get('filter', 'pending')
    
    query = Complaint.query
    if hostel_id:
        query = query.filter_by(hostel_id=int(hostel_id))
        
    if status_filter == 'pending':
        query = query.filter(Complaint.verification_status.in_(['Pending Verification', 'Needs Info', 'Physical Inspection']))
    elif status_filter == 'declined':
        query = query.filter_by(verification_status='Declined')
    elif status_filter == 'approved':
        query = query.filter_by(verification_status='Approved')
        
    flagged_complaints = query.order_by(Complaint.created_at.desc()).all()
    for c in flagged_complaints:
        c.check_overdue()
        
    pending_count = Complaint.query.filter(Complaint.verification_status.in_(['Pending Verification', 'Needs Info', 'Physical Inspection'])).count()
    hostels = Hostel.query.all()
    
    return render_template(
        'warden/complaint_verification_queue.html',
        complaints=flagged_complaints,
        pending_count=pending_count,
        hostels=hostels,
        selected_hostel=hostel_id,
        selected_filter=status_filter
    )

@complaints_bp.route('/warden/<int:complaint_id>/verification-action', methods=['POST'])
@login_required
@role_required('warden', 'founder', 'superadmin')
def warden_verification_action(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    action = request.form.get('action') # 'approve', 'decline', 'request_info', 'inspection'
    remarks = request.form.get('remarks', '').strip()
    override_priority = request.form.get('override_priority')
    override_authenticity = request.form.get('override_authenticity')
    
    now = datetime.utcnow()
    old_status = complaint.status
    
    if override_priority and override_priority in ['Highest Priority', 'High Priority', 'Medium Priority', 'Low Priority']:
        complaint.final_priority = override_priority
        complaint.priority_overridden_by_warden = True
        
    if override_authenticity and override_authenticity in ['Likely Genuine', 'Needs Verification', 'Potentially Suspicious']:
        complaint.ai_authenticity = override_authenticity

    if action == 'approve':
        complaint.status = 'Submitted' # Moves forward to employee assignment
        complaint.verification_status = 'Approved'
        complaint.warden_decision = 'Approved'
        complaint.warden_decision_remarks = remarks or 'Verified and approved by hostel administration.'
        complaint.verified_by_warden_id = current_user.id
        complaint.verification_timestamp = now
        
        # History
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status=old_status,
            new_status='Submitted',
            updated_by_user_id=current_user.id,
            remarks=f"Warden verified & approved complaint. Remarks: {complaint.warden_decision_remarks}"
        )
        db.session.add(history)
        db.session.commit()
        
        # Notify student
        NotificationService.send_notification(
            user_id=complaint.student.user_id,
            title="Complaint Verified & Approved",
            message=f"Your complaint {complaint.complaint_code} was verified by administration and scheduled for maintenance assignment.",
            notification_type='complaint',
            link_url=url_for('complaints.student_complaints')
        )
        
        AuditService.log_action(current_user.id, 'Approved Verified Complaint', 'Complaints', record_id=complaint.complaint_code, new_value=remarks)
        flash(f'Complaint {complaint.complaint_code} verified and approved successfully!', 'success')
        return redirect(url_for('complaints.warden_verification_queue'))
        
    elif action in ['decline', 'reject']:
        remarks = remarks or 'Declined by hostel warden.'
        complaint.status = 'Declined'
        complaint.verification_status = 'Declined'
        complaint.warden_decision = 'Declined'
        complaint.warden_decision_remarks = remarks
        complaint.verified_by_warden_id = current_user.id
        complaint.verification_timestamp = now
        
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status=old_status,
            new_status='Declined',
            updated_by_user_id=current_user.id,
            remarks=f"Warden declined complaint. Reason: {remarks}"
        )
        db.session.add(history)
        db.session.commit()
        
        NotificationService.send_notification(
            user_id=complaint.student.user_id,
            title="Complaint Declined",
            message=f"Complaint {complaint.complaint_code} was declined by administration: {remarks}",
            notification_type='complaint',
            link_url=url_for('complaints.student_complaints')
        )
        
        AuditService.log_action(current_user.id, 'Declined Complaint', 'Complaints', record_id=complaint.complaint_code, new_value=remarks)
        flash(f'Complaint {complaint.complaint_code} has been declined.', 'warning')
        return redirect(url_for('complaints.warden_verification_queue'))
        
    elif action == 'request_info':
        complaint.verification_status = 'Needs Info'
        complaint.warden_decision = 'Request More Info'
        complaint.warden_decision_remarks = remarks or 'Please provide additional photos or clarifications regarding room access.'
        complaint.verified_by_warden_id = current_user.id
        complaint.verification_timestamp = now
        
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status=old_status,
            new_status='Pending Warden Verification',
            updated_by_user_id=current_user.id,
            remarks=f"Warden requested additional information: {remarks}"
        )
        db.session.add(history)
        db.session.commit()
        
        NotificationService.send_notification(
            user_id=complaint.student.user_id,
            title="Information Requested on Complaint",
            message=f"Administration requested more info for {complaint.complaint_code}: {complaint.warden_decision_remarks}",
            notification_type='complaint',
            link_url=url_for('complaints.student_complaints')
        )
        
        AuditService.log_action(current_user.id, 'Requested Information on Complaint', 'Complaints', record_id=complaint.complaint_code, new_value=remarks)
        flash(f'Clarification request dispatched to student for {complaint.complaint_code}.', 'info')
        return redirect(url_for('complaints.warden_verification_queue'))
        
    elif action == 'inspection':
        complaint.verification_status = 'Physical Inspection'
        complaint.warden_decision = 'Needs Physical Inspection'
        complaint.warden_decision_remarks = remarks or 'Physical site verification scheduled by hostel staff.'
        complaint.verified_by_warden_id = current_user.id
        complaint.verification_timestamp = now
        
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status=old_status,
            new_status='Pending Warden Verification',
            updated_by_user_id=current_user.id,
            remarks=f"Marked for physical inspection. Remarks: {remarks}"
        )
        db.session.add(history)
        db.session.commit()
        
        AuditService.log_action(current_user.id, 'Scheduled Physical Inspection', 'Complaints', record_id=complaint.complaint_code, new_value=remarks)
        flash(f'Complaint {complaint.complaint_code} marked for physical on-site inspection.', 'primary')
        return redirect(url_for('complaints.warden_verification_queue'))
        
    flash('Unrecognized verification action.', 'warning')
    return redirect(url_for('complaints.warden_verification_queue'))

@complaints_bp.route('/warden')
@login_required
@role_required('warden')
def warden_complaints():
    hostel_id = request.args.get('hostel')
    category = request.args.get('category')
    priority = request.args.get('priority')
    status = request.args.get('status')
    
    query = Complaint.query
    if hostel_id:
        query = query.filter_by(hostel_id=int(hostel_id))
    if category:
        query = query.filter_by(category=category)
    if priority:
        query = query.filter_by(final_priority=priority)
    if status:
        query = query.filter_by(status=status)
        
    complaints = query.order_by(Complaint.created_at.desc()).all()
    for c in complaints:
        c.check_overdue()
        
    hostels = Hostel.query.all()
    categories = [
        'Water Supply', 'Electricity', 'Wi-Fi / Internet', 
        'Plumbing', 'Cleanliness', 'Room Maintenance', 'Furniture', 'Other'
    ]
    
    return render_template(
        'warden/complaints.html',
        complaints=complaints,
        hostels=hostels,
        categories=categories,
        selected_hostel=hostel_id,
        selected_category=category,
        selected_priority=priority,
        selected_status=status
    )

@complaints_bp.route('/warden/<int:complaint_id>')
@login_required
@role_required('warden')
def warden_complaint_detail(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    complaint.check_overdue()
    
    # Get AI Employee Recommendations
    recommendations = EmployeeRecommendationAiService.get_recommendations_for_complaint(complaint)
    
    # Get Duplicates (Filtered for integrity)
    raw_duplicates = ComplaintDuplicateSuggestion.query.filter(
        (ComplaintDuplicateSuggestion.primary_complaint_id == complaint.id) |
        (ComplaintDuplicateSuggestion.duplicate_complaint_id == complaint.id)
    ).all()
    duplicate_suggestions = [
        d for d in raw_duplicates
        if d.primary_complaint and d.duplicate_complaint and d.primary_complaint.student and d.duplicate_complaint.student
    ]
    
    # Active incident groups in this hostel
    incident_groups = ComplaintIncidentGroup.query.filter_by(hostel_id=complaint.hostel_id, is_active=True).all()
    
    return render_template(
        'warden/complaint_detail.html',
        complaint=complaint,
        recommendations=recommendations,
        duplicate_suggestions=duplicate_suggestions,
        incident_groups=incident_groups
    )

@complaints_bp.route('/warden/<int:complaint_id>/override-priority', methods=['POST'])
@login_required
@role_required('warden')
def override_priority(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    new_priority = request.form.get('new_priority')
    override_reason = request.form.get('override_reason', '').strip()
    
    if new_priority in ['Highest Priority', 'Medium Priority', 'Low Priority']:
        old_priority = complaint.final_priority
        complaint.final_priority = new_priority
        complaint.priority_overridden_by_warden = True
        
        # Add to history
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status=complaint.status,
            new_status=complaint.status,
            updated_by_user_id=current_user.id,
            remarks=f"Warden overridden priority from {old_priority} to {new_priority}. Reason: {override_reason}"
        )
        db.session.add(history)
        db.session.commit()
        
        AuditService.log_action(
            current_user.id,
            'Override Complaint Priority',
            'Complaints',
            record_id=complaint.complaint_code,
            previous_value=old_priority,
            new_value=f"{new_priority} ({override_reason})"
        )
        flash(f'Priority updated to {new_priority}.', 'success')
        
    return redirect(url_for('complaints.warden_complaint_detail', complaint_id=complaint.id))

@complaints_bp.route('/warden/<int:complaint_id>/assign', methods=['POST'])
@login_required
@role_required('warden')
def assign_employee(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    employee_id = request.form.get('employee_id')
    deadline_hours = int(request.form.get('deadline_hours', complaint.deadline_hours or 48))
    warden_instructions = request.form.get('instructions', '').strip()
    
    employee = EmployeeProfile.query.get_or_404(employee_id)
    
    old_status = complaint.status
    complaint.assigned_employee_id = employee.id
    complaint.status = 'Assigned'
    complaint.deadline_hours = deadline_hours
    complaint.deadline_at = datetime.utcnow() + timedelta(hours=deadline_hours)
    complaint.check_overdue()
    
    # Increment employee workload
    employee.current_workload += 1
    
    # Create corresponding Task (collision-proof)
    last_task = db.session.query(db.func.max(Task.id)).scalar() or 0
    task_code = f"TSK-2026-{1001 + last_task}"
    while Task.query.filter_by(task_code=task_code).first() is not None:
        last_task += 1
        task_code = f"TSK-2026-{1001 + last_task}"
    task = Task(
        task_code=task_code,
        title=f"Repair: {complaint.title}",
        description=f"{complaint.description}\n\nWarden Instructions: {warden_instructions or 'Standard resolution required.'}",
        complaint_id=complaint.id,
        employee_id=employee.id,
        hostel_id=complaint.hostel_id,
        priority=complaint.final_priority,
        status='Assigned',
        deadline_at=complaint.deadline_at,
        created_by_warden_id=current_user.id
    )
    db.session.add(task)
    
    # History
    history = ComplaintStatusHistory(
        complaint_id=complaint.id,
        old_status=old_status,
        new_status='Assigned',
        updated_by_user_id=current_user.id,
        remarks=f"Assigned to {employee.full_name} ({employee.designation}). Deadline: {deadline_hours}h. Work order {task_code}."
    )
    db.session.add(history)
    db.session.commit()
    
    # Notifications
    if employee.user_id:
        NotificationService.send_notification(
            user_id=employee.user_id,
            title="New Maintenance Task Assigned",
            message=f"Work Order {task_code}: {complaint.title} at {complaint.hostel.name} Room {complaint.room_number}.",
            notification_type='task',
            link_url=url_for('employee.dashboard')
        )
        
    NotificationService.send_notification(
        user_id=complaint.student.user_id,
        title="Complaint Status: Assigned",
        message=f"Your complaint {complaint.complaint_code} has been assigned to {employee.full_name} ({employee.designation}).",
        notification_type='complaint',
        link_url=url_for('complaints.student_complaints')
    )
    
    AuditService.log_action(current_user.id, 'Assigned Employee to Complaint', 'Complaints', record_id=complaint.complaint_code, new_value=employee.employee_id)
    flash(f"Complaint successfully assigned to {employee.full_name}. Task {task_code} generated.", 'success')
    from app.services.security_service import get_safe_redirect_target
    next_url = get_safe_redirect_target(
        request.form.get('next') or request.referrer,
        url_for('complaints.warden_complaint_detail', complaint_id=complaint.id)
    )
    return redirect(next_url)

@complaints_bp.route('/warden/<int:complaint_id>/quick-resolve', methods=['POST'])
@login_required
@role_required('warden')
def quick_resolve(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    remarks = request.form.get('remarks', 'Work completed and verified by warden.').strip()
    if not remarks:
        remarks = 'Work completed and verified by warden.'
    
    old_status = complaint.status
    complaint.status = 'Resolved'
    complaint.resolved_at = datetime.utcnow()
    complaint.is_overdue = False
    complaint.resolution_remarks = remarks
    
    if complaint.assigned_employee:
        complaint.assigned_employee.current_workload = max(0, complaint.assigned_employee.current_workload - 1)
        
    for t in complaint.tasks:
        t.status = 'Verified'
        t.verified_at = datetime.utcnow()
        
    history = ComplaintStatusHistory(
        complaint_id=complaint.id,
        old_status=old_status,
        new_status='Resolved',
        updated_by_user_id=current_user.id,
        remarks=remarks
    )
    db.session.add(history)
    db.session.commit()
    
    NotificationService.send_notification(
        user_id=complaint.student.user_id,
        title="Complaint Resolved",
        message=f"Your complaint {complaint.complaint_code} has been resolved! Please rate the service quality.",
        notification_type='complaint',
        link_url=url_for('complaints.student_complaints')
    )
    flash(f"Complaint {complaint.complaint_code} successfully marked as Solved!", "success")
    from app.services.security_service import get_safe_redirect_target
    next_url = get_safe_redirect_target(
        request.form.get('next') or request.referrer,
        url_for('complaints.warden_complaints')
    )
    return redirect(next_url)

@complaints_bp.route('/warden/<int:complaint_id>/verify-resolution', methods=['POST'])
@login_required
@role_required('warden')
def verify_resolution(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    action = request.form.get('action') # 'approve' or 'reopen'
    remarks = request.form.get('remarks', '').strip()
    
    if action == 'approve':
        old_status = complaint.status
        complaint.status = 'Resolved'
        complaint.resolved_at = datetime.utcnow()
        complaint.is_overdue = False
        if remarks:
            complaint.resolution_remarks = remarks
        
        # Decrement employee workload
        if complaint.assigned_employee:
            complaint.assigned_employee.current_workload = max(0, complaint.assigned_employee.current_workload - 1)
            
        # Update associated task
        for t in complaint.tasks:
            t.status = 'Verified'
            t.verified_at = datetime.utcnow()
            
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status=old_status,
            new_status='Resolved',
            updated_by_user_id=current_user.id,
            remarks=f"Warden verified resolution. {remarks}"
        )
        db.session.add(history)
        db.session.commit()
        
        NotificationService.send_notification(
            user_id=complaint.student.user_id,
            title="Complaint Resolved",
            message=f"Your complaint {complaint.complaint_code} has been resolved! Please rate the service quality.",
            notification_type='complaint',
            link_url=url_for('complaints.student_complaints')
        )
        flash(f'Complaint {complaint.complaint_code} marked as Resolved and Verified!', 'success')
        
    elif action == 'reopen':
        complaint.status = 'In Progress'
        history = ComplaintStatusHistory(
            complaint_id=complaint.id,
            old_status='Completed',
            new_status='In Progress',
            updated_by_user_id=current_user.id,
            remarks=f"Warden requested rework. Remarks: {remarks}"
        )
        db.session.add(history)
        db.session.commit()
        flash('Work order returned to staff for rework.', 'warning')
        
    return redirect(url_for('complaints.warden_complaint_detail', complaint_id=complaint.id))

@complaints_bp.route('/warden/work-done-queue')
@login_required
@role_required('warden')
def warden_work_done_queue():
    complaints = Complaint.query.filter(
        Complaint.status != 'Resolved',
        Complaint.status != 'Declined'
    ).order_by(Complaint.updated_at.desc()).all()
    
    return render_template(
        'warden/work_done_queue.html',
        complaints=complaints,
        worker_done_count=len(complaints)
    )
