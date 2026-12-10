from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.models import (
    User, StudentProfile, EmployeeProfile, StaffContact, Hostel, Branch, 
    ParentContact, Complaint, StudentMovement, Task, Announcement, Notification, 
    MessFeedback, AuditLog, ComplaintDuplicateSuggestion, MaintenanceInsight,
    MovementNotificationLog
)
from app.extensions import db
from app.services.notification_service import NotificationService
from app.services.audit_service import AuditService

warden_bp = Blueprint('warden', __name__)

@warden_bp.route('/dashboard')
@login_required
@role_required('warden')
def dashboard():
    # 1. Resident & Occupancy Stats
    total_approved = StudentProfile.query.filter_by(approval_status='approved').count()
    pending_registrations = StudentProfile.query.filter_by(approval_status='pending').count()
    inside_count = StudentProfile.query.filter_by(approval_status='approved', current_movement_status='INSIDE').count()
    outside_count = StudentProfile.query.filter_by(approval_status='approved', current_movement_status='OUTSIDE').count()
    
    # 2. Hostel-Wise Resident & Occupancy Breakdown (Krishna, Tunga, Bhadra, Sharavathi)
    hostels = Hostel.query.all()
    hostel_occupancy = {}
    for h in hostels:
        h_total = StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved').count()
        h_inside = StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved', current_movement_status='INSIDE').count()
        h_outside = StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved', current_movement_status='OUTSIDE').count()
        
        # Overdue outings
        overdue_in_hostel = StudentMovement.query.filter(
            StudentMovement.hostel_id == h.id,
            StudentMovement.is_active == True,
            StudentMovement.expected_return_at < datetime.now()
        ).count()
        
        hostel_occupancy[h.name] = {
            'hostel': h,
            'total': h_total,
            'inside': h_inside,
            'outside': h_outside,
            'overdue': overdue_in_hostel
        }
        
    # 3. Overall Overdue Outings
    overdue_movements = StudentMovement.query.filter(
        StudentMovement.is_active == True,
        StudentMovement.expected_return_at < datetime.now()
    ).all()
    
    # 4. Complaint Stats
    total_complaints = Complaint.query.count()
    highest_priority_complaints = Complaint.query.filter_by(final_priority='Highest Priority').count()
    medium_priority_complaints = Complaint.query.filter_by(final_priority='Medium Priority').count()
    low_priority_complaints = Complaint.query.filter_by(final_priority='Low Priority').count()
    resolved_complaints = Complaint.query.filter_by(status='Resolved').count()
    
    # Check overdue complaints
    all_active_complaints = Complaint.query.filter(Complaint.status.in_(['Submitted', 'Pending', 'Assigned', 'In Progress'])).all()
    overdue_complaints_count = sum(1 for c in all_active_complaints if c.check_overdue())
    
    # Urgent Complaints (Submitted or Pending with Highest Priority)
    urgent_complaints = Complaint.query.filter(
        Complaint.final_priority == 'Highest Priority',
        Complaint.status.in_(['Submitted', 'Pending', 'Assigned', 'In Progress'])
    ).order_by(Complaint.created_at.desc()).limit(5).all()
    
    # 5. Employees & Maintenance Stats
    total_employees = EmployeeProfile.query.filter_by(status='active').count()
    active_tasks = Task.query.filter(Task.status.in_(['Assigned', 'Accepted', 'In Progress'])).count()
    
    # 6. Recent Registrations Pending
    recent_pending = StudentProfile.query.filter_by(approval_status='pending').order_by(StudentProfile.created_at.desc()).limit(5).all()
    
    # 7. Recent Movements
    recent_movements = StudentMovement.query.order_by(StudentMovement.actual_exit_at.desc()).limit(6).all()
    
    # 8. Unread duplicate suggestions & pending verifications (Filtered for integrity)
    raw_duplicate_suggestions = ComplaintDuplicateSuggestion.query.filter_by(status='suggested').limit(20).all()
    duplicate_suggestions = [
        d for d in raw_duplicate_suggestions
        if d.primary_complaint and d.duplicate_complaint and d.primary_complaint.student and d.duplicate_complaint.student
    ][:5]
    pending_verifications_count = Complaint.query.filter(
        Complaint.verification_status.in_(['Pending Verification', 'Needs Info', 'Physical Inspection'])
    ).count()
    all_employees = EmployeeProfile.query.filter_by(status='active').all()
    
    # 9. All Complaints in Work Done Queue (Awaiting Warden Final Official Resolution)
    work_done_query = Complaint.query.filter(
        Complaint.status != 'Resolved',
        Complaint.status != 'Declined'
    ).order_by(Complaint.updated_at.desc())
    worker_done_count = work_done_query.count()
    worker_done_complaints = work_done_query.limit(15).all()
    
    return render_template(
        'warden/dashboard.html',
        total_approved=total_approved,
        pending_registrations=pending_registrations,
        inside_count=inside_count,
        outside_count=outside_count,
        hostel_occupancy=hostel_occupancy,
        overdue_count=len(overdue_movements),
        overdue_movements=overdue_movements,
        total_complaints=total_complaints,
        highest_priority_complaints=highest_priority_complaints,
        medium_priority_complaints=medium_priority_complaints,
        low_priority_complaints=low_priority_complaints,
        resolved_complaints=resolved_complaints,
        overdue_complaints_count=overdue_complaints_count,
        urgent_complaints=urgent_complaints,
        total_employees=total_employees,
        active_tasks=active_tasks,
        recent_pending=recent_pending,
        recent_movements=recent_movements,
        duplicate_suggestions=duplicate_suggestions,
        pending_verifications_count=pending_verifications_count,
        all_employees=all_employees,
        worker_done_complaints=worker_done_complaints,
        worker_done_count=worker_done_count
    )

@warden_bp.route('/approvals')
@login_required
@role_required('warden')
def approvals():
    pending_students = StudentProfile.query.filter_by(approval_status='pending').order_by(StudentProfile.created_at.desc()).all()
    approved_students = StudentProfile.query.filter_by(approval_status='approved').order_by(StudentProfile.created_at.desc()).limit(20).all()
    rejected_students = StudentProfile.query.filter_by(approval_status='rejected').order_by(StudentProfile.created_at.desc()).limit(10).all()
    return render_template(
        'warden/approvals.html',
        pending_students=pending_students,
        approved_students=approved_students,
        rejected_students=rejected_students
    )

@warden_bp.route('/approvals/<int:student_id>/action', methods=['POST'])
@login_required
@role_required('warden')
def approval_action(student_id):
    student = StudentProfile.query.get_or_404(student_id)
    action = request.form.get('action') # 'approve' or 'reject'
    
    if action == 'approve':
        student.approval_status = 'approved'
        student.rejection_reason = None
        student.current_movement_status = 'INSIDE'
        
        # Optional room/hostel update by warden during verification
        new_room = request.form.get('room_number')
        new_usn = request.form.get('usn', '').strip().upper()
        if new_room:
            student.room_number = new_room.strip().upper()
        if new_usn:
            student.usn = new_usn
            
        # Automatically verify parent contact upon student approval
        for parent in student.parent_contacts:
            parent.is_verified = True
            parent.verified_by_warden_id = current_user.id
            parent.verified_at = datetime.utcnow()

        db.session.commit()
        
        NotificationService.send_notification(
            user_id=student.user_id,
            title="Hostel Registration Approved",
            message=f"Welcome to {student.hostel.name} Hostel! Your registration has been approved. You now have full access to your portal.",
            notification_type='registration',
            link_url=url_for('student.dashboard')
        )
        AuditService.log_action(current_user.id, 'Approved Student Registration', 'Registration', record_id=student.student_id)
        flash(f'Registration for {student.full_name} ({student.student_id}) approved successfully!', 'success')
        
    elif action == 'reject':
        reason = request.form.get('rejection_reason', 'Failed document or eligibility verification.').strip()
        student.approval_status = 'rejected'
        student.rejection_reason = reason
        db.session.commit()
        
        NotificationService.send_notification(
            user_id=student.user_id,
            title="Hostel Registration Declined",
            message=f"Your registration application for {student.hostel.name} was declined: {reason}",
            notification_type='registration',
            link_url=url_for('auth.registration_status')
        )
        AuditService.log_action(current_user.id, 'Rejected Student Registration', 'Registration', record_id=student.student_id, new_value=reason)
        flash(f'Registration for {student.full_name} has been rejected.', 'warning')
        
    return redirect(url_for('warden.approvals'))

@warden_bp.route('/students')
@login_required
@role_required('warden')
def students():
    hostel_filter = request.args.get('hostel')
    branch_filter = request.args.get('branch')
    search_query = request.args.get('q', '').strip()
    
    query = StudentProfile.query.filter_by(approval_status='approved')
    
    if hostel_filter:
        query = query.filter_by(hostel_id=int(hostel_filter))
    if branch_filter:
        query = query.filter_by(branch_id=int(branch_filter))
    if search_query:
        query = query.filter(
            (StudentProfile.full_name.ilike(f"%{search_query}%")) |
            (StudentProfile.student_id.ilike(f"%{search_query}%")) |
            (StudentProfile.usn.ilike(f"%{search_query}%")) |
            (StudentProfile.room_number.ilike(f"%{search_query}%"))
        )
        
    students_list = query.order_by(StudentProfile.student_id).all()
    hostels = Hostel.query.all()
    branches = Branch.query.all()
    
    return render_template(
        'warden/students.html',
        students=students_list,
        hostels=hostels,
        branches=branches,
        selected_hostel=hostel_filter,
        selected_branch=branch_filter,
        search_query=search_query
    )

@warden_bp.route('/students/<int:student_id>/verify-parent', methods=['POST'])
@login_required
@role_required('warden')
def verify_parent_contact(student_id):
    student = StudentProfile.query.get_or_404(student_id)
    parent = ParentContact.query.filter_by(student_id=student.id).first()
    
    if not parent:
        flash('No parent contact record found for this student.', 'warning')
        return redirect(url_for('warden.students'))
        
    parent.is_verified = True
    parent.verified_by_warden_id = current_user.id
    parent.verified_at = datetime.utcnow()
    db.session.commit()
    
    AuditService.log_action(current_user.id, 'Verified Parent Contact', 'Parent Contact', record_id=str(parent.id))
    flash(f'Parent phone ({parent.parent_phone}) verified for {student.full_name}. Automatic SMS alerts are now active.', 'success')
    return redirect(url_for('warden.students'))

@warden_bp.route('/movements')
@login_required
@role_required('warden')
def movements():
    hostel_id = request.args.get('hostel')
    status_filter = request.args.get('status') # 'active' (outside) or 'returned' (inside)
    search = request.args.get('q', '').strip()
    
    query = StudentMovement.query.join(StudentProfile)
    
    if hostel_id:
        query = query.filter(StudentMovement.hostel_id == int(hostel_id))
    if status_filter == 'active':
        query = query.filter(StudentMovement.is_active == True)
    elif status_filter == 'returned':
        query = query.filter(StudentMovement.is_active == False)
    elif status_filter == 'overdue':
        query = query.filter(StudentMovement.is_active == True, StudentMovement.expected_return_at < datetime.now())
        
    if search:
        query = query.filter(
            (StudentProfile.full_name.ilike(f"%{search}%")) |
            (StudentProfile.student_id.ilike(f"%{search}%")) |
            (StudentProfile.room_number.ilike(f"%{search}%")) |
            (StudentMovement.destination.ilike(f"%{search}%"))
        )
        
    movements_list = query.order_by(StudentMovement.actual_exit_at.desc()).limit(100).all()
    hostels = Hostel.query.all()
    
    # Calculate live stats
    total_inside = StudentProfile.query.filter_by(approval_status='approved', current_movement_status='INSIDE').count()
    total_outside = StudentProfile.query.filter_by(approval_status='approved', current_movement_status='OUTSIDE').count()
    overdue_count = StudentMovement.query.filter(StudentMovement.is_active == True, StudentMovement.expected_return_at < datetime.now()).count()
    
    # Recent Parent SMS Dispatch Logs
    sms_logs = MovementNotificationLog.query.order_by(MovementNotificationLog.sent_at.desc()).limit(25).all()
    sms_provider = current_app.config.get('SMS_PROVIDER', 'demo').upper()

    return render_template(
        'warden/movements.html',
        movements=movements_list,
        hostels=hostels,
        total_inside=total_inside,
        total_outside=total_outside,
        overdue_count=overdue_count,
        selected_hostel=hostel_id,
        selected_status=status_filter,
        search=search,
        sms_logs=sms_logs,
        sms_provider=sms_provider
    )

@warden_bp.route('/employees')
@login_required
@role_required('warden')
def employees():
    employees_list = EmployeeProfile.query.order_by(EmployeeProfile.status, EmployeeProfile.full_name).all()
    hostels = Hostel.query.all()
    return render_template('warden/employees.html', employees=employees_list, hostels=hostels)

@warden_bp.route('/employees/create', methods=['GET', 'POST'])
@login_required
@role_required('warden')
def create_employee():
    hostels = Hostel.query.all()
    
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        phone_number = request.form.get('phone_number', '').strip()
        email = request.form.get('email', '').strip().lower()
        designation = request.form.get('designation', '').strip()
        specialization = request.form.get('specialization', 'General Maintenance')
        educational_qual = request.form.get('educational_qualification', '').strip()
        technical_qual = request.form.get('technical_qualification', '').strip()
        skills = request.form.get('skills', '').strip()
        certifications = request.form.get('certifications', '').strip()
        exp_years = float(request.form.get('work_experience_years', 1.0))
        assigned_hostel_id = request.form.get('assigned_hostel_id')
        responsibilities = request.form.get('responsibilities', '').strip()
        is_login_enabled = bool(request.form.get('is_login_enabled'))
        password = request.form.get('password', 'Staff@123')
        
        # Validations
        if not full_name or not phone_number or not designation:
            flash('Full Name, Phone Number, and Designation are mandatory.', 'danger')
            return render_template('warden/employee_form.html', hostels=hostels)
            
        emp_count = EmployeeProfile.query.count()
        emp_id = f"EMP-2026-{101 + emp_count}"
        
        user_id = None
        if is_login_enabled:
            if not email:
                flash('Email is required for login-enabled staff accounts.', 'danger')
                return render_template('warden/employee_form.html', hostels=hostels)
            if User.query.filter_by(email=email).first():
                flash('An account with this email already exists.', 'danger')
                return render_template('warden/employee_form.html', hostels=hostels)
                
            user = User(email=email, role='employee', is_active_account=True)
            user.set_password(password)
            db.session.add(user)
            db.session.flush()
            user_id = user.id
            
        emp = EmployeeProfile(
            user_id=user_id,
            employee_id=emp_id,
            full_name=full_name,
            phone_number=phone_number,
            email=email if email else None,
            designation=designation,
            educational_qualification=educational_qual,
            technical_qualification=technical_qual,
            skills=skills,
            certifications=certifications,
            work_experience_years=exp_years,
            specialization=specialization,
            assigned_hostel_id=int(assigned_hostel_id) if assigned_hostel_id else None,
            responsibilities=responsibilities,
            current_workload=0,
            is_available=True,
            is_login_enabled=is_login_enabled,
            is_contact_only=(not is_login_enabled),
            status='active'
        )
        db.session.add(emp)
        db.session.flush()
        
        # Also create or link staff contact directory entry if assigned to a hostel
        if assigned_hostel_id:
            staff_contact = StaffContact(
                employee_profile_id=emp.id,
                name=full_name,
                designation=designation,
                phone_number=phone_number,
                hostel_id=int(assigned_hostel_id),
                duty_timing='8:00 AM - 5:00 PM',
                assigned_block='All Floors',
                is_emergency=False,
                is_active=True
            )
            db.session.add(staff_contact)
            
        db.session.commit()
        AuditService.log_action(current_user.id, 'Created Employee Record', 'Employee Management', record_id=emp_id)
        flash(f'Employee {full_name} ({emp_id}) added successfully!', 'success')
        return redirect(url_for('warden.employees'))
        
    return render_template('warden/employee_form.html', hostels=hostels)

@warden_bp.route('/contacts')
@login_required
@role_required('warden')
def contacts():
    hostels = Hostel.query.all()
    contacts_list = StaffContact.query.order_by(StaffContact.hostel_id, StaffContact.designation).all()
    return render_template('warden/contacts.html', contacts=contacts_list, hostels=hostels)

@warden_bp.route('/contacts/update-phone', methods=['POST'])
@login_required
@role_required('warden')
def update_contact_phone():
    contact_id = request.form.get('contact_id')
    new_phone = request.form.get('phone_number', '').strip()
    
    contact = StaffContact.query.get_or_404(contact_id)
    if not new_phone or len(new_phone) < 10:
        flash('Valid phone number required.', 'danger')
        return redirect(url_for('warden.contacts'))
        
    old_phone = contact.phone_number
    contact.phone_number = new_phone
    
    # Also update employee profile if linked
    if contact.employee_profile:
        contact.employee_profile.phone_number = new_phone
        
    db.session.commit()
    AuditService.log_action(
        current_user.id,
        'Updated Staff Contact Phone',
        'Staff Directory',
        record_id=str(contact.id),
        previous_value=old_phone,
        new_value=new_phone
    )
    flash(f"Phone number for {contact.name} updated to {new_phone}. Immediately visible in {contact.hostel.name} student directory.", 'success')
    return redirect(url_for('warden.contacts'))

@warden_bp.route('/announcements', methods=['GET', 'POST'])
@login_required
@role_required('warden')
def announcements():
    hostels = Hostel.query.all()
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'General')
        hostel_id = request.form.get('hostel_id')
        
        if not title or not description:
            flash('Title and description are required.', 'danger')
            return redirect(url_for('warden.announcements'))
            
        ann = Announcement(
            title=title,
            description=description,
            category=category,
            hostel_id=int(hostel_id) if hostel_id else None,
            publication_date=datetime.utcnow().date(),
            is_active=True,
            created_by_warden_id=current_user.id
        )
        db.session.add(ann)
        db.session.commit()
        
        # Broadcast notification to relevant students
        target_students = StudentProfile.query.filter_by(approval_status='approved')
        if hostel_id:
            target_students = target_students.filter_by(hostel_id=int(hostel_id))
        for stu in target_students.all():
            NotificationService.send_notification(
                user_id=stu.user_id,
                title=f"Hostel Announcement: {title}",
                message=description[:120] + '...',
                notification_type='announcement',
                link_url=url_for('student.announcements')
            )
            
        AuditService.log_action(current_user.id, 'Published Announcement', 'Announcements', record_id=str(ann.id))
        flash('Announcement published and dispatched to student dashboards!', 'success')
        return redirect(url_for('warden.announcements'))
        
    all_ann = Announcement.query.order_by(Announcement.publication_date.desc()).all()
    return render_template('warden/announcements.html', announcements=all_ann, hostels=hostels)

@warden_bp.route('/work-done-queue')
@login_required
@role_required('warden')
def work_done_queue():
    return redirect(url_for('complaints.warden_work_done_queue'))

@warden_bp.route('/analytics')
@login_required
@role_required('warden')
def analytics_alias():
    return redirect(url_for('reports.analytics'))

@warden_bp.route('/intelligence')
@login_required
@role_required('warden')
def intelligence_alias():
    return redirect(url_for('reports.intelligence_reports'))
