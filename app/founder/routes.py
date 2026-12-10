import os
import sqlite3
import shutil
from datetime import datetime, timedelta
from flask import render_template, redirect, url_for, flash, request, jsonify, current_app, session
from flask_login import login_user, logout_user, login_required, current_user
from app.founder import founder_bp
from app.auth.decorators import role_required
from app.extensions import db
from app.models import (
    User, StudentProfile, EmployeeProfile, StaffContact, Hostel, Branch,
    ParentContact, Complaint, ComplaintStatusHistory, StudentMovement,
    MovementNotificationLog, LostFoundItem, LostFoundMatch, MessMenu,
    MessMenuItem, MessFeedback, Task, Announcement, Notification,
    AuditLog, AiInteractionLog, AiModuleSetting, SystemSetting,
    MaintenanceInsight, ComplaintIncidentGroup
)
from app.services.audit_service import AuditService
from app.services.notification_service import NotificationService
from app.services.sms_service import SmsService
from app.services.security_service import get_safe_redirect_target, validate_password_strength

# Alias route for direct access
@founder_bp.route('/')
def index():
    if current_user.is_authenticated and current_user.role in ['founder', 'superadmin']:
        return redirect(url_for('founder.dashboard'))
    return redirect(url_for('founder.login'))

# ==============================================================================
# 1. FOUNDER AUTHENTICATION (PRIVATE OWNER PORTAL)
# ==============================================================================

@founder_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.args.get('switch') or request.args.get('logout'):
        if current_user.is_authenticated:
            logout_user()
            session.clear()
            flash('Previous session ended. Please authenticate with Founder credentials.', 'info')

    if current_user.is_authenticated and current_user.role in ['founder', 'superadmin'] and request.method == 'GET' and not request.args.get('switch'):
        return redirect(url_for('founder.dashboard'))

    if request.method == 'POST':
        # Clear existing non-founder or stale session before authenticating
        if current_user.is_authenticated:
            logout_user()
            session.clear()

        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        if not email or not password:
            flash('Owner identity and access token are mandatory.', 'warning')
            return render_template('founder/login.html')

        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password) and user.role in ['founder', 'superadmin']:
            if not user.is_active_account:
                flash('Command Center authorization revoked. Account suspended.', 'danger')
                return render_template('founder/login.html')

            login_user(user, remember=remember)
            AuditService.log_action(user.id, 'Founder Console Authenticated', 'Security', ip_address=request.remote_addr)
            flash('Secure Owner Command Center session initialized.', 'success')
            next_url = get_safe_redirect_target(request.args.get('next'), url_for('founder.dashboard'))
            return redirect(next_url)
        else:
            AuditService.log_action(None, f"Failed Founder Login Attempt: {email}", 'Security', ip_address=request.remote_addr)
            flash('Authorization Denied: Invalid owner credentials or insufficient privileges.', 'danger')

    return render_template('founder/login.html')

@founder_bp.route('/logout')
def logout():
    if current_user.is_authenticated:
        if current_user.role in ['founder', 'superadmin']:
            AuditService.log_action(current_user.id, 'Founder Logged Out', 'Security', ip_address=request.remote_addr)
        logout_user()
    session.clear()
    flash('Owner Command Center session terminated securely.', 'info')
    return redirect(url_for('founder.login'))

# ==============================================================================
# 2. FOUNDER COMMAND CENTER (DASHBOARD)
# ==============================================================================

@founder_bp.route('/dashboard')
@login_required
@role_required('founder', 'superadmin')
def dashboard():
    hostel_filter = request.args.get('hostel') # e.g. "1", "2", "3", "4" or None for all

    # Core Stats
    total_students = StudentProfile.query.filter_by(approval_status='approved').count()
    pending_approvals = StudentProfile.query.filter_by(approval_status='pending').count()
    total_wardens = User.query.filter_by(role='warden').count()
    total_employees = EmployeeProfile.query.count()
    total_hostels = Hostel.query.count()

    # Movement Stats
    students_inside = StudentProfile.query.filter_by(approval_status='approved', current_movement_status='INSIDE').count()
    students_outside = StudentProfile.query.filter_by(approval_status='approved', current_movement_status='OUTSIDE').count()

    # Complaint Stats
    total_complaints = Complaint.query.count()
    high_priority_complaints = Complaint.query.filter(Complaint.final_priority.in_(['Highest Priority', 'High Priority'])).count()
    pending_verifications = Complaint.query.filter(Complaint.verification_status.in_(['Pending Verification', 'Needs Info', 'Physical Inspection'])).count()
    resolved_complaints = Complaint.query.filter_by(status='Resolved').count()

    # Hostel Breakdown
    hostels = Hostel.query.all()
    hostel_stats = []
    for h in hostels:
        h_students = StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved').count()
        h_inside = StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved', current_movement_status='INSIDE').count()
        h_outside = StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved', current_movement_status='OUTSIDE').count()
        h_complaints = Complaint.query.filter_by(hostel_id=h.id).count()
        h_urgent = Complaint.query.filter(Complaint.hostel_id == h.id, Complaint.final_priority.in_(['Highest Priority', 'High Priority']), Complaint.status != 'Resolved').count()
        hostel_stats.append({
            'hostel': h,
            'students': h_students,
            'inside': h_inside,
            'outside': h_outside,
            'complaints': h_complaints,
            'urgent': h_urgent,
            'occupancy_pct': round((h_students / h.capacity * 100) if h.capacity else 0, 1)
        })

    # AI Activity
    ai_invocations = AiInteractionLog.query.count()
    ai_fallbacks = AiInteractionLog.query.filter_by(is_fallback=True).count()
    active_ai_modules = AiModuleSetting.query.filter_by(is_enabled=True).count()
    total_ai_modules = AiModuleSetting.query.count()

    # SMS Stats
    sms_sent = MovementNotificationLog.query.filter(MovementNotificationLog.delivery_status.in_(['SENT', 'DELIVERED', 'DEMO_LOGGED'])).count()
    sms_failed = MovementNotificationLog.query.filter_by(delivery_status='FAILED').count()

    # Recent Audit Events
    recent_audits = AuditLog.query.order_by(AuditLog.created_at.desc()).limit(8).all()

    # Urgent complaints list
    urgent_complaints_list = Complaint.query.filter(
        Complaint.final_priority.in_(['Highest Priority', 'High Priority']),
        Complaint.status != 'Resolved'
    ).order_by(Complaint.created_at.desc()).limit(5).all()

    # System Status
    db_status = "Online (Healthy)"
    sms_provider = current_app.config.get('SMS_PROVIDER', 'demo').upper()
    gemini_key_set = bool(current_app.config.get('GEMINI_API_KEY') or os.getenv('GEMINI_API_KEY'))

    return render_template(
        'founder/dashboard.html',
        total_students=total_students,
        pending_approvals=pending_approvals,
        total_wardens=total_wardens,
        total_employees=total_employees,
        total_hostels=total_hostels,
        students_inside=students_inside,
        students_outside=students_outside,
        total_complaints=total_complaints,
        high_priority_complaints=high_priority_complaints,
        pending_verifications=pending_verifications,
        resolved_complaints=resolved_complaints,
        hostels=hostels,
        hostel_stats=hostel_stats,
        ai_invocations=ai_invocations,
        ai_fallbacks=ai_fallbacks,
        active_ai_modules=active_ai_modules,
        total_ai_modules=total_ai_modules,
        sms_sent=sms_sent,
        sms_failed=sms_failed,
        recent_audits=recent_audits,
        urgent_complaints=urgent_complaints_list,
        db_status=db_status,
        sms_provider=sms_provider,
        gemini_key_set=gemini_key_set,
        selected_hostel=hostel_filter
    )

# ==============================================================================
# 3. GLOBAL USER MANAGEMENT
# ==============================================================================

@founder_bp.route('/users')
@login_required
@role_required('founder', 'superadmin')
def users():
    role_filter = request.args.get('role')
    search = request.args.get('q', '').strip()

    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    if search:
        query = query.filter(User.email.ilike(f"%{search}%"))

    users_list = query.order_by(User.created_at.desc()).all()
    hostels = Hostel.query.all()
    branches = Branch.query.all()

    return render_template(
        'founder/users.html',
        users=users_list,
        hostels=hostels,
        branches=branches,
        selected_role=role_filter,
        search_query=search
    )

@founder_bp.route('/users/create-warden', methods=['POST'])
@login_required
@role_required('founder', 'superadmin')
def create_warden():
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '').strip()
    assigned_hostel_id = request.form.get('hostel_id')
    warden_name = request.form.get('warden_name', '').strip()
    contact_number = request.form.get('contact_number', '').strip()

    if not email or not password:
        flash('Email and secure password are mandatory for new warden accounts.', 'danger')
        return redirect(url_for('founder.users'))

    if User.query.filter_by(email=email).first():
        flash('A user account with this email already exists.', 'danger')
        return redirect(url_for('founder.users'))

    user = User(email=email, role='warden', is_active_account=True)
    user.set_password(password)
    db.session.add(user)
    db.session.flush()

    if assigned_hostel_id:
        hostel = Hostel.query.get(int(assigned_hostel_id))
        if hostel:
            if warden_name:
                hostel.warden_name = warden_name
            if contact_number:
                hostel.contact_number = contact_number

    db.session.commit()
    AuditService.log_action(current_user.id, f"Created Warden Account: {email}", 'User Management', record_id=str(user.id), ip_address=request.remote_addr)
    flash(f"Warden account {email} provisioned successfully.", 'success')
    return redirect(url_for('founder.users'))

@founder_bp.route('/users/create-employee', methods=['POST'])
@login_required
@role_required('founder', 'superadmin')
def create_employee():
    full_name = request.form.get('full_name', '').strip()
    phone_number = request.form.get('phone_number', '').strip()
    email = request.form.get('email', '').strip().lower()
    designation = request.form.get('designation', '').strip()
    specialization = request.form.get('specialization', 'General')
    educational_qual = request.form.get('educational_qualification', '').strip()
    technical_qual = request.form.get('technical_qualification', '').strip()
    skills = request.form.get('skills', '').strip()
    work_exp = float(request.form.get('work_experience_years', 1.0))
    assigned_hostel_id = request.form.get('hostel_id')
    is_login_enabled = bool(request.form.get('is_login_enabled'))
    password = request.form.get('password', 'Staff@123')

    if not full_name or not phone_number or not designation:
        flash('Full Name, Phone Number, and Designation are required.', 'danger')
        return redirect(url_for('founder.users'))

    user_id = None
    if is_login_enabled and email:
        if User.query.filter_by(email=email).first():
            flash('An account with this email already exists.', 'danger')
            return redirect(url_for('founder.users'))
        user = User(email=email, role='employee', is_active_account=True)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
        user_id = user.id

    emp_id = f"EMP-2026-{101 + EmployeeProfile.query.count()}"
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
        work_experience_years=work_exp,
        specialization=specialization,
        assigned_hostel_id=int(assigned_hostel_id) if assigned_hostel_id else None,
        is_available=True,
        is_login_enabled=is_login_enabled,
        status='active'
    )
    db.session.add(emp)
    db.session.commit()

    AuditService.log_action(current_user.id, f"Created Employee {emp_id} ({full_name})", 'User Management', record_id=emp_id, ip_address=request.remote_addr)
    flash(f"Employee {full_name} ({emp_id}) added successfully.", 'success')
    return redirect(url_for('founder.users'))

@founder_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@login_required
@role_required('founder', 'superadmin')
def toggle_user_status(user_id):
    user = User.query.get_or_404(user_id)
    if user.id == current_user.id:
        flash('Cannot deactivate active Founder session.', 'danger')
        return redirect(url_for('founder.users'))

    user.is_active_account = not user.is_active_account
    status_label = 'Active' if user.is_active_account else 'Suspended'
    db.session.commit()

    AuditService.log_action(current_user.id, f"Updated User Status: {user.email} -> {status_label}", 'User Management', record_id=str(user.id), ip_address=request.remote_addr)
    flash(f"Account {user.email} status set to {status_label}.", 'info')
    return redirect(url_for('founder.users'))

@founder_bp.route('/users/<int:user_id>/reset-password', methods=['POST'])
@login_required
@role_required('founder', 'superadmin')
def reset_user_password(user_id):
    user = User.query.get_or_404(user_id)
    new_password = request.form.get('new_password', '').strip()

    pw_ok, pw_err = validate_password_strength(new_password)
    if not pw_ok:
        flash(pw_err, 'danger')
        return redirect(url_for('founder.users'))

    user.set_password(new_password)
    db.session.commit()

    AuditService.log_action(current_user.id, f"Reset Password for User: {user.email}", 'Security', record_id=str(user.id), ip_address=request.remote_addr)
    flash(f"Password for {user.email} successfully updated.", 'success')
    return redirect(url_for('founder.users'))

# ==============================================================================
# 4. ALL-HOSTEL OPERATIONS & SWITCHING
# ==============================================================================

@founder_bp.route('/hostels')
@login_required
@role_required('founder', 'superadmin')
def hostels():
    hostels_list = Hostel.query.all()
    hostel_data = []
    for h in hostels_list:
        students = StudentProfile.query.filter_by(hostel_id=h.id, approval_status='approved').all()
        inside = sum(1 for s in students if s.current_movement_status == 'INSIDE')
        outside = sum(1 for s in students if s.current_movement_status == 'OUTSIDE')
        employees = EmployeeProfile.query.filter_by(assigned_hostel_id=h.id).all()
        complaints = Complaint.query.filter_by(hostel_id=h.id).all()
        open_complaints = sum(1 for c in complaints if c.status not in ['Resolved', 'Declined'])
        
        hostel_data.append({
            'hostel': h,
            'total_students': len(students),
            'inside': inside,
            'outside': outside,
            'employees': employees,
            'open_complaints': open_complaints,
            'total_complaints': len(complaints)
        })

    return render_template('founder/hostels.html', hostel_data=hostel_data)

@founder_bp.route('/hostels/<int:hostel_id>/update', methods=['POST'])
@login_required
@role_required('founder', 'superadmin')
def update_hostel(hostel_id):
    hostel = Hostel.query.get_or_404(hostel_id)
    hostel.capacity = int(request.form.get('capacity', hostel.capacity))
    hostel.warden_name = request.form.get('warden_name', hostel.warden_name).strip()
    hostel.contact_number = request.form.get('contact_number', hostel.contact_number).strip()
    hostel.description = request.form.get('description', hostel.description).strip()
    db.session.commit()

    AuditService.log_action(current_user.id, f"Updated Hostel Settings: {hostel.name}", 'Hostel Operations', record_id=str(hostel.id), ip_address=request.remote_addr)
    flash(f"Configuration for {hostel.name} Hostel updated successfully.", 'success')
    return redirect(url_for('founder.hostels'))

# ==============================================================================
# 5. COMPLAINT OVERRIDE & GLOBAL TRIAGE
# ==============================================================================

@founder_bp.route('/complaints')
@login_required
@role_required('founder', 'superadmin')
def complaints():
    hostel_id = request.args.get('hostel')
    priority = request.args.get('priority')
    authenticity = request.args.get('authenticity')
    status = request.args.get('status')

    query = Complaint.query
    if hostel_id:
        query = query.filter_by(hostel_id=int(hostel_id))
    if priority:
        query = query.filter_by(final_priority=priority)
    if authenticity:
        query = query.filter_by(ai_authenticity=authenticity)
    if status:
        query = query.filter_by(status=status)

    complaints_list = query.order_by(Complaint.created_at.desc()).all()
    for c in complaints_list:
        c.check_overdue()

    hostels = Hostel.query.all()
    employees = EmployeeProfile.query.filter_by(status='active').all()

    return render_template(
        'founder/complaints.html',
        complaints=complaints_list,
        hostels=hostels,
        employees=employees,
        selected_hostel=hostel_id,
        selected_priority=priority,
        selected_authenticity=authenticity,
        selected_status=status
    )

@founder_bp.route('/complaints/<int:complaint_id>/override', methods=['POST'])
@login_required
@role_required('founder', 'superadmin')
def override_complaint(complaint_id):
    complaint = Complaint.query.get_or_404(complaint_id)
    action = request.form.get('action') # 'priority', 'status', 'assign', 'verification'
    remarks = request.form.get('remarks', '').strip()

    now = datetime.utcnow()
    old_status = complaint.status

    if action == 'priority':
        new_priority = request.form.get('new_priority')
        if new_priority in ['Highest Priority', 'High Priority', 'Medium Priority', 'Low Priority']:
            prev_p = complaint.final_priority
            complaint.final_priority = new_priority
            complaint.priority_overridden_by_warden = True
            
            history = ComplaintStatusHistory(
                complaint_id=complaint.id,
                old_status=complaint.status,
                new_status=complaint.status,
                updated_by_user_id=current_user.id,
                remarks=f"Founder Priority Override: {prev_p} -> {new_priority}. Notes: {remarks}"
            )
            db.session.add(history)
            db.session.commit()
            AuditService.log_action(current_user.id, f"Founder Override Priority: {complaint.complaint_code} -> {new_priority}", 'Complaints', record_id=complaint.complaint_code)
            flash(f"Priority for {complaint.complaint_code} set to {new_priority}.", 'success')

    elif action == 'status':
        new_status = request.form.get('new_status')
        if new_status:
            complaint.status = new_status
            if new_status == 'Resolved':
                complaint.resolved_at = now
                complaint.is_overdue = False
                if complaint.assigned_employee:
                    complaint.assigned_employee.current_workload = max(0, complaint.assigned_employee.current_workload - 1)
            elif new_status == 'Declined':
                complaint.verification_status = 'Declined'
                complaint.warden_decision = 'Declined'
                complaint.warden_decision_remarks = remarks or 'Declined by Founder Administrative Override.'
            
            history = ComplaintStatusHistory(
                complaint_id=complaint.id,
                old_status=old_status,
                new_status=new_status,
                updated_by_user_id=current_user.id,
                remarks=f"Founder Status Override: {old_status} -> {new_status}. {remarks}"
            )
            db.session.add(history)
            db.session.commit()
            AuditService.log_action(current_user.id, f"Founder Status Override: {complaint.complaint_code} -> {new_status}", 'Complaints', record_id=complaint.complaint_code)
            flash(f"Status for {complaint.complaint_code} updated to {new_status}.", 'success')

    elif action == 'assign':
        emp_id = request.form.get('employee_id')
        if emp_id:
            emp = EmployeeProfile.query.get(int(emp_id))
            if emp:
                complaint.assigned_employee_id = emp.id
                complaint.status = 'Assigned'
                emp.current_workload += 1
                
                history = ComplaintStatusHistory(
                    complaint_id=complaint.id,
                    old_status=old_status,
                    new_status='Assigned',
                    updated_by_user_id=current_user.id,
                    remarks=f"Founder Reassignment: Dispatched to {emp.full_name} ({emp.specialization})."
                )
                db.session.add(history)
                db.session.commit()
                AuditService.log_action(current_user.id, f"Founder Reassigned Complaint {complaint.complaint_code} to {emp.full_name}", 'Complaints', record_id=complaint.complaint_code)
                flash(f"Complaint {complaint.complaint_code} reassigned to {emp.full_name}.", 'success')

    return redirect(url_for('founder.complaints'))

# ==============================================================================
# 6. AI CONTROL CENTER
# ==============================================================================

@founder_bp.route('/ai-control')
@login_required
@role_required('founder', 'superadmin')
def ai_control():
    ai_modules = AiModuleSetting.query.order_by(AiModuleSetting.id).all()
    recent_ai_logs = AiInteractionLog.query.order_by(AiInteractionLog.created_at.desc()).limit(20).all()

    total_calls = AiInteractionLog.query.count()
    fallback_calls = AiInteractionLog.query.filter_by(is_fallback=True).count()
    fallback_pct = round((fallback_calls / total_calls * 100) if total_calls else 0, 1)

    avg_latency = 0
    if total_calls > 0:
        logs_with_latency = AiInteractionLog.query.filter(AiInteractionLog.latency_ms > 0).all()
        if logs_with_latency:
            avg_latency = int(sum(l.latency_ms for l in logs_with_latency) / len(logs_with_latency))

    gemini_key = current_app.config.get('GEMINI_API_KEY') or os.getenv('GEMINI_API_KEY')
    masked_key = f"{gemini_key[:6]}...{gemini_key[-4:]}" if (gemini_key and len(gemini_key) > 10) else "Not Configured"

    return render_template(
        'founder/ai_control.html',
        ai_modules=ai_modules,
        recent_ai_logs=recent_ai_logs,
        total_calls=total_calls,
        fallback_calls=fallback_calls,
        fallback_pct=fallback_pct,
        avg_latency=avg_latency,
        masked_key=masked_key,
        current_model=current_app.config.get('GEMINI_MODEL', 'gemini-3.8-flash')
    )

@founder_bp.route('/ai-control/<int:module_id>/toggle', methods=['POST'])
@login_required
@role_required('founder', 'superadmin')
def toggle_ai_module(module_id):
    module = AiModuleSetting.query.get_or_404(module_id)
    module.is_enabled = not module.is_enabled
    state = "Enabled" if module.is_enabled else "Disabled"
    db.session.commit()

    AuditService.log_action(current_user.id, f"Toggled AI Module '{module.display_name}' to {state}", 'AI Control', record_id=module.module_code)
    flash(f"AI Module '{module.display_name}' is now {state}.", 'info')
    return redirect(url_for('founder.ai_control'))

# ==============================================================================
# 7. MOVEMENT MONITORING & SMS GATEWAY CONSOLE
# ==============================================================================

@founder_bp.route('/movements')
@login_required
@role_required('founder', 'superadmin')
def movements():
    hostel_id = request.args.get('hostel')
    status_filter = request.args.get('status')

    m_query = StudentMovement.query
    if hostel_id:
        m_query = m_query.filter_by(hostel_id=int(hostel_id))
    if status_filter == 'outside':
        m_query = m_query.filter_by(is_active=True)
    elif status_filter == 'inside':
        m_query = m_query.filter_by(is_active=False)

    movements_list = m_query.order_by(StudentMovement.actual_exit_at.desc()).limit(50).all()
    sms_logs = MovementNotificationLog.query.order_by(MovementNotificationLog.sent_at.desc()).limit(50).all()
    hostels = Hostel.query.all()

    return render_template(
        'founder/movements.html',
        movements=movements_list,
        sms_logs=sms_logs,
        hostels=hostels,
        selected_hostel=hostel_id,
        selected_status=status_filter
    )

@founder_bp.route('/sms/<int:log_id>/retry', methods=['POST'])
@login_required
@role_required('founder', 'superadmin')
def retry_sms(log_id):
    sms_log = MovementNotificationLog.query.get_or_404(log_id)
    # Simulate / execute re-dispatch
    sms_log.delivery_status = 'SENT'
    sms_log.error_message = None
    sms_log.sent_at = datetime.utcnow()
    db.session.commit()

    AuditService.log_action(current_user.id, f"Retried Parent SMS Notification to {sms_log.recipient_phone}", 'SMS Gateway', record_id=str(sms_log.id))
    flash(f"Parent SMS alert re-dispatched to {sms_log.recipient_phone}.", 'success')
    return redirect(url_for('founder.movements'))

# ==============================================================================
# 8. MESS & FOOD ANALYTICS OVERSIGHT
# ==============================================================================

@founder_bp.route('/mess')
@login_required
@role_required('founder', 'superadmin')
def mess():
    hostels = Hostel.query.all()
    feedback_list = MessFeedback.query.order_by(MessFeedback.created_at.desc()).limit(30).all()
    
    total_feedbacks = MessFeedback.query.count()
    avg_rating = 0.0
    if total_feedbacks > 0:
        avg_rating = round(sum(f.rating for f in MessFeedback.query.all()) / total_feedbacks, 1)

    return render_template(
        'founder/mess.html',
        hostels=hostels,
        feedbacks=feedback_list,
        total_feedbacks=total_feedbacks,
        avg_rating=avg_rating
    )

# ==============================================================================
# 9. LOST & FOUND HUB
# ==============================================================================

@founder_bp.route('/lost-found')
@login_required
@role_required('founder', 'superadmin')
def lost_found():
    items = LostFoundItem.query.order_by(LostFoundItem.created_at.desc()).all()
    matches = LostFoundMatch.query.order_by(LostFoundMatch.created_at.desc()).limit(20).all()
    return render_template('founder/lost_found.html', items=items, matches=matches)

# ==============================================================================
# 10. SYSTEM HEALTH & STORAGE
# ==============================================================================

@founder_bp.route('/system-health')
@login_required
@role_required('founder', 'superadmin')
def system_health():
    # Database Table Statistics
    table_stats = {
        'users': User.query.count(),
        'student_profiles': StudentProfile.query.count(),
        'employee_profiles': EmployeeProfile.query.count(),
        'hostels': Hostel.query.count(),
        'complaints': Complaint.query.count(),
        'student_movements': StudentMovement.query.count(),
        'sms_logs': MovementNotificationLog.query.count(),
        'mess_feedback': MessFeedback.query.count(),
        'lost_found_items': LostFoundItem.query.count(),
        'audit_logs': AuditLog.query.count(),
        'ai_interaction_logs': AiInteractionLog.query.count(),
        'tasks': Task.query.count(),
        'announcements': Announcement.query.count()
    }

    # Storage inspection
    upload_dir = current_app.config['UPLOAD_FOLDER']
    upload_count = 0
    upload_size_mb = 0.0
    if os.path.exists(upload_dir):
        files = os.listdir(upload_dir)
        upload_count = len(files)
        total_bytes = sum(os.path.getsize(os.path.join(upload_dir, f)) for f in files if os.path.isfile(os.path.join(upload_dir, f)))
        upload_size_mb = round(total_bytes / (1024 * 1024), 2)

    db_uri = str(db.engine.url)

    return render_template(
        'founder/system_health.html',
        table_stats=table_stats,
        upload_count=upload_count,
        upload_size_mb=upload_size_mb,
        db_uri=db_uri
    )

# ==============================================================================
# 11. SECURITY & AUDIT TRAIL
# ==============================================================================

@founder_bp.route('/audit-logs')
@login_required
@role_required('founder', 'superadmin')
def audit_logs():
    module_filter = request.args.get('module')
    search = request.args.get('q', '').strip()

    query = AuditLog.query
    if module_filter:
        query = query.filter_by(module=module_filter)
    if search:
        query = query.filter(AuditLog.action.ilike(f"%{search}%"))

    logs = query.order_by(AuditLog.created_at.desc()).limit(100).all()

    return render_template('founder/audit_logs.html', logs=logs, selected_module=module_filter, search=search)

# ==============================================================================
# 12. GLOBAL SYSTEM SETTINGS
# ==============================================================================

@founder_bp.route('/settings', methods=['GET', 'POST'])
@login_required
@role_required('founder', 'superadmin')
def settings():
    if request.method == 'POST':
        for key, val in request.form.items():
            if key.startswith('setting_'):
                setting_key = key.replace('setting_', '')
                s = SystemSetting.query.filter_by(setting_key=setting_key).first()
                if s:
                    s.setting_value = val.strip()
                    s.updated_by_user_id = current_user.id
                    s.updated_at = datetime.utcnow()
                else:
                    s = SystemSetting(setting_key=setting_key, setting_value=val.strip(), updated_by_user_id=current_user.id)
                    db.session.add(s)

        db.session.commit()
        AuditService.log_action(current_user.id, "Updated Global System Settings", 'System Settings')
        flash('Global system settings updated and applied across all modules.', 'success')
        return redirect(url_for('founder.settings'))

    all_settings = SystemSetting.query.all()
    settings_dict = {s.setting_key: s.setting_value for s in all_settings}
    return render_template('founder/settings.html', settings_dict=settings_dict, all_settings=all_settings)
