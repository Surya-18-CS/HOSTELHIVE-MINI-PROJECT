import os
import re
import hashlib
import secrets
import socket
from datetime import datetime
from urllib.parse import urlparse, urlunparse
from sqlalchemy import func
from flask import Blueprint, render_template, redirect, url_for, flash, request, session, current_app
from flask_login import login_user, logout_user, login_required, current_user
from itsdangerous import URLSafeTimedSerializer, SignatureExpired, BadSignature
from app.models import User, StudentProfile, EmployeeProfile, Hostel, Branch, ParentContact
from app.extensions import db
from app.services.notification_service import NotificationService
from app.services.audit_service import AuditService
from app.services.sms_service import TelegramService
from app.services.security_service import get_safe_redirect_target, validate_password_strength

auth_bp = Blueprint('auth', __name__)


def _password_sig(user):
    return hashlib.sha256((user.password_hash or '').encode('utf-8')).hexdigest()[:16]


def _create_single_use_reset_token(user):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='password-reset-salt')
    return serializer.dumps({'email': user.email, 'sig': _password_sig(user)})

@auth_bp.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.args.get('switch') or request.args.get('logout'):
        if current_user.is_authenticated:
            logout_user()
            session.clear()
            flash('Previous session ended. Please sign in with your student credentials.', 'info')

    if request.method == 'POST':
        # Clear existing session before authenticating new user
        if current_user.is_authenticated:
            logout_user()
            session.clear()

        identifier = request.form.get('identifier', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        if not identifier or not password:
            flash('Please enter your Student ID / Email and password.', 'warning')
            return render_template('auth/student_login.html')

        # Find student by Email OR Student ID OR USN
        user = None
        if '@' in identifier:
            user = User.query.filter_by(email=identifier, role='student').first()
        else:
            profile = StudentProfile.query.filter(
                (StudentProfile.student_id == identifier) | 
                ((StudentProfile.usn != None) & (StudentProfile.usn == identifier))
            ).first()
            if profile:
                user = profile.user

        if user and user.check_password(password):
            if not user.is_active_account:
                flash('Your account has been deactivated. Please contact the hostel warden.', 'danger')
                return render_template('auth/student_login.html')

            # Check registration approval status
            profile = user.student_profile
            if profile and profile.approval_status == 'pending':
                login_user(user, remember=remember)
                flash('Your registration is currently awaiting warden approval. Read-only status displayed.', 'info')
                return redirect(url_for('auth.registration_status'))
            elif profile and profile.approval_status == 'rejected':
                flash(f'Your registration was declined by the warden. Reason: {profile.rejection_reason or "Verification failed."}', 'danger')
                return render_template('auth/student_login.html')

            login_user(user, remember=remember)
            flash(f'Welcome back, {profile.full_name if profile else "Student"}!', 'success')
            next_page = get_safe_redirect_target(request.args.get('next'), url_for('student.dashboard'))
            return redirect(next_page)
        else:
            flash('Invalid Student ID / Email or Password. Please try again.', 'danger')

    return render_template('auth/student_login.html')

@auth_bp.route('/warden/login', methods=['GET', 'POST'])
def warden_login():
    if request.args.get('switch') or request.args.get('logout'):
        if current_user.is_authenticated:
            logout_user()
            session.clear()
            flash('Previous session ended. Please sign in with your warden credentials.', 'info')

    if request.method == 'POST':
        # Clear existing session before authenticating new user
        if current_user.is_authenticated:
            logout_user()
            session.clear()

        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        if not email or not password:
            flash('Please provide registered warden email and password.', 'warning')
            return render_template('auth/warden_login.html')

        user = User.query.filter_by(email=email, role='warden').first()
        if user and user.check_password(password):
            if not user.is_active_account:
                flash('Administrative account is inactive.', 'danger')
                return render_template('auth/warden_login.html')

            login_user(user, remember=remember)
            AuditService.log_action(user.id, 'Warden Logged In', 'Authentication')
            flash('Authenticated successfully to Hostel Administration.', 'success')
            next_page = get_safe_redirect_target(request.args.get('next'), url_for('warden.dashboard'))
            return redirect(next_page)
        else:
            flash('Invalid administration credentials. Access restricted.', 'danger')

    return render_template('auth/warden_login.html')

@auth_bp.route('/employee/login', methods=['GET', 'POST'])
def employee_login():
    if request.args.get('switch') or request.args.get('logout'):
        if current_user.is_authenticated:
            logout_user()
            session.clear()
            flash('Previous session ended. Please sign in with your employee credentials.', 'info')

    if request.method == 'POST':
        # Clear existing session before authenticating new user
        if current_user.is_authenticated:
            logout_user()
            session.clear()

        identifier = request.form.get('identifier', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        if not identifier or not password:
            flash('Please provide Employee ID / Email and password.', 'warning')
            return render_template('auth/employee_login.html')

        user = None
        if '@' in identifier:
            user = User.query.filter_by(email=identifier, role='employee').first()
        else:
            emp = EmployeeProfile.query.filter_by(employee_id=identifier).first()
            if emp:
                user = emp.user

        if user and user.check_password(password):
            if not user.is_active_account:
                flash('Staff account is inactive. Please contact administration.', 'danger')
                return render_template('auth/employee_login.html')

            login_user(user, remember=remember)
            flash(f'Welcome, {user.employee_profile.full_name if user.employee_profile else "Staff"}!', 'success')
            next_page = get_safe_redirect_target(request.args.get('next'), url_for('employee.dashboard'))
            return redirect(next_page)
        else:
            flash('Invalid Employee ID / Email or Password.', 'danger')

    return render_template('auth/employee_login.html')

@auth_bp.route('/parent/login', methods=['GET', 'POST'])
def parent_login():
    if request.args.get('switch') or request.args.get('logout'):
        if current_user.is_authenticated:
            logout_user()
            session.clear()
            flash('Previous session ended. Please sign in with your parent credentials.', 'info')

    if request.method == 'POST':
        # Clear existing session before authenticating new user
        if current_user.is_authenticated:
            logout_user()
            session.clear()

        parent_phone_raw = request.form.get('parent_phone', '').strip()
        parent_name_input = request.form.get('parent_name', '').strip()
        student_id_input = request.form.get('student_identifier', '').strip()
        remember = bool(request.form.get('remember', True))

        if not parent_phone_raw or not parent_name_input:
            flash('Please enter both your registered Parent Mobile Number and Parent Full Name.', 'warning')
            return render_template('auth/parent_login.html', form_data=request.form)

        clean_input_phone = re.sub(r'\D', '', parent_phone_raw)[-10:]
        if len(clean_input_phone) < 10:
            flash('Please enter a valid 10-digit mobile number.', 'warning')
            return render_template('auth/parent_login.html', form_data=request.form)

        clean_name = re.sub(r'\s+', ' ', parent_name_input.lower().strip())

        # Find matching ParentContact record(s) with exact normalized phone & full name
        all_contacts = ParentContact.query.all()
        matched_contact = None

        for contact in all_contacts:
            c_phone = re.sub(r'\D', '', contact.parent_phone or '')[-10:]
            c_name = re.sub(r'\s+', ' ', (contact.parent_name or '').lower().strip())

            if c_phone == clean_input_phone and c_name and clean_name == c_name:
                if student_id_input:
                    s = contact.student
                    sid_clean = student_id_input.lower()
                    stu_match = (
                        sid_clean == (s.student_id or '').lower() or
                        (s.usn and sid_clean == s.usn.lower()) or
                        sid_clean == re.sub(r'\s+', ' ', (s.full_name or '').lower().strip())
                    )
                    if stu_match:
                        matched_contact = contact
                        break
                else:
                    matched_contact = contact
                    break

        if not matched_contact:
            flash(
                'No parent account found matching the provided Name and Phone Number. '
                'Please verify that the details match what was entered during your ward\'s registration.',
                'danger'
            )
            return render_template('auth/parent_login.html', form_data=request.form)

        student = matched_contact.student
        if not student:
            flash('Associated student record could not be found.', 'danger')
            return render_template('auth/parent_login.html', form_data=request.form)

        # Ensure parent has an active User account with role='parent'
        parent_user = matched_contact.user
        if not parent_user:
            email = f"parent_{matched_contact.id}_{clean_input_phone}@hostelhive.local"
            parent_user = User.query.filter_by(email=email).first()
            if not parent_user:
                parent_user = User(
                    email=email,
                    role='parent',
                    is_active_account=True
                )
                parent_user.set_password(secrets.token_urlsafe(24))
                db.session.add(parent_user)
                db.session.flush()

            matched_contact.user_id = parent_user.id
            db.session.commit()

        if not parent_user.is_active_account:
            flash('Parent access has been disabled. Please contact the hostel administration.', 'danger')
            return render_template('auth/parent_login.html')

        login_user(parent_user, remember=remember)
        session['parent_contact_id'] = matched_contact.id
        
        try:
            AuditService.log_action(
                parent_user.id,
                f"Parent Logged In ({matched_contact.parent_name} - Ward: {student.full_name})",
                "Authentication"
            )
        except Exception:
            pass

        # Enforce mandatory Telegram Bot activation once for newly created student accounts
        if getattr(matched_contact, 'telegram_setup_required', False) and not (matched_contact.telegram_chat_id or '').strip():
            flash(
                f'Step 1 verified for {matched_contact.parent_name}! Activate the HostelHive Telegram Alert Bot below to unlock the Parent Portal.',
                'info'
            )
            return redirect(url_for('parent.telegram_setup'))

        flash(
            f'Welcome, {matched_contact.parent_name}! Successfully connected to your ward {student.full_name}\'s portal ({student.hostel.name} Hostel).',
            'success'
        )
        next_page = get_safe_redirect_target(request.args.get('next'), url_for('parent.dashboard'))
        return redirect(next_page)

    return render_template('auth/parent_login.html')

@auth_bp.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.args.get('switch') or request.args.get('logout'):
        if current_user.is_authenticated:
            logout_user()
            session.clear()
            flash('Previous session ended. You can now register as a new resident.', 'info')

    hostels = Hostel.query.all()
    branches = Branch.query.all()

    if request.method == 'POST':
        # Clear existing session to prevent cross-account pollution
        if current_user.is_authenticated:
            logout_user()
            session.clear()

        full_name = request.form.get('full_name', '').strip()
        phone_raw = request.form.get('phone_number', '').strip()
        phone_number = re.sub(r'[^\d+]', '', phone_raw)
        email = request.form.get('email', '').strip().lower()
        room_number = request.form.get('room_number', '').strip().upper()
        branch_id = request.form.get('branch_id')
        hostel_id = request.form.get('hostel_id')
        year_of_study = request.form.get('year_of_study', 1)
        usn = request.form.get('usn', '').strip().upper() # OPTIONAL USN
        parent_name = request.form.get('parent_name', '').strip()
        parent_phone_raw = request.form.get('parent_phone', '').strip()
        parent_phone = re.sub(r'[^\d+]', '', parent_phone_raw)
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # Validations
        errors = []
        if not full_name or len(full_name) < 2:
            errors.append('Please enter your full legal name.')
        if not phone_number or len(re.sub(r'\D', '', phone_number)) < 10:
            errors.append('Valid 10-digit mobile number required.')
        if not email or '@' not in email or '.' not in email:
            errors.append('Valid email address required.')
        if not room_number:
            errors.append('Room number is mandatory.')
        if not branch_id:
            errors.append('Please select your academic branch.')
        if not hostel_id:
            errors.append('Please select your assigned hostel (Krishna, Tunga, Bhadra, or Sharavathi).')
        if not parent_name:
            errors.append('Parent / Guardian name is mandatory for student safety.')
        if not parent_phone or len(re.sub(r'\D', '', parent_phone)) < 10:
            errors.append('Valid parent phone number is required for emergency and movement notifications.')
        if password != confirm_password:
            errors.append('Passwords do not match.')
        pw_ok, pw_err = validate_password_strength(password)
        if not pw_ok:
            errors.append(pw_err)

        # Check existing email
        if User.query.filter_by(email=email).first():
            errors.append('An account with this email already exists. Please sign in or use another email.')

        # Check existing USN if provided
        if usn and StudentProfile.query.filter_by(usn=usn).first():
            errors.append('This USN is already registered with another student.')

        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('auth/student_register.html', hostels=hostels, branches=branches, form_data=request.form)

        try:
            # Generate Internal Unique Student ID: STU-2026-XXXX (Robust collision-free generator)
            existing_ids = [p.student_id for p in StudentProfile.query.all() if p.student_id]
            numbers = []
            for sid in existing_ids:
                m = re.search(r'(\d+)$', sid)
                if m:
                    numbers.append(int(m.group(1)))
            next_num = max(numbers) + 1 if numbers else 1001
            student_id_code = f"STU-2026-{next_num}"
            while StudentProfile.query.filter_by(student_id=student_id_code).first():
                next_num += 1
                student_id_code = f"STU-2026-{next_num}"

            # Create User
            user = User(
                email=email,
                role='student',
                is_active_account=True
            )
            user.set_password(password)
            db.session.add(user)
            db.session.flush()

            # Create Student Profile with 'pending' status
            profile = StudentProfile(
                user_id=user.id,
                student_id=student_id_code,
                usn=usn if usn else None, # Nullable USN!
                full_name=full_name,
                phone_number=phone_number,
                room_number=room_number,
                branch_id=int(branch_id),
                hostel_id=int(hostel_id),
                year_of_study=int(year_of_study),
                approval_status='pending',
                current_movement_status='INSIDE'
            )
            db.session.add(profile)
            db.session.flush()

            # Create mandatory Parent User & Contact record
            clean_parent_digits = re.sub(r'\D', '', parent_phone)[-10:]
            parent_email = f"parent_{profile.id}_{clean_parent_digits}@hostelhive.local"
            parent_user = User(
                email=parent_email,
                role='parent',
                is_active_account=True
            )
            parent_user.set_password(f"ParentPass@{clean_parent_digits}")
            db.session.add(parent_user)
            db.session.flush()

            parent_contact = ParentContact(
                user_id=parent_user.id,
                student_id=profile.id,
                parent_name=parent_name,
                parent_phone=parent_phone,
                telegram_setup_required=True,
                relationship='Parent / Guardian',
                is_verified=False # Verified upon warden approval
            )
            db.session.add(parent_contact)
            db.session.commit()

            # Notify Wardens
            selected_hostel = Hostel.query.get(int(hostel_id))
            try:
                NotificationService.notify_wardens(
                    title="New Student Registration Pending",
                    message=f"{full_name} ({student_id_code}) applied for {selected_hostel.name if selected_hostel else 'Hostel'}. Approval required.",
                    notification_type='registration',
                    link_url=url_for('warden.approvals')
                )
            except Exception:
                pass

            try:
                AuditService.log_action(user.id, 'Student Registration Submitted', 'Registration', record_id=student_id_code)
            except Exception:
                pass

            flash(f'Registration submitted successfully! Your generated Student ID is {student_id_code}. Please log in once the warden approves your registration. Note: Parents will be asked to activate the Telegram Alert Bot on first Parent Portal sign-in.', 'success')
            return redirect(url_for('auth.student_login'))

        except Exception as e:
            db.session.rollback()
            flash(f'Registration could not be completed due to a database error: {str(e)}', 'danger')
            return render_template('auth/student_register.html', hostels=hostels, branches=branches, form_data=request.form)

    return render_template('auth/student_register.html', hostels=hostels, branches=branches)

@auth_bp.route('/registration-status')
@login_required
def registration_status():
    if current_user.role != 'student':
        return redirect(url_for('landing.index'))
    return render_template('auth/registration_status.html', student=current_user.student_profile)

def _build_reset_url(token):
    """Builds a password reset URL reachable from both this PC and mobile devices on Wi-Fi."""
    reset_path = url_for('auth.reset_password', token=token, _external=False)
    public_base = (os.getenv('PUBLIC_BASE_URL') or current_app.config.get('PUBLIC_BASE_URL') or '').strip().rstrip('/')
    if public_base:
        return f"{public_base}{reset_path}"

    reset_url = url_for('auth.reset_password', token=token, _external=True)
    if current_app.config.get('TESTING'):
        return reset_url

    parsed = urlparse(reset_url)
    if parsed.hostname in ('127.0.0.1', 'localhost'):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(0.5)
            s.connect(('8.8.8.8', 80))
            lan_ip = s.getsockname()[0]
            s.close()
            if lan_ip and not lan_ip.startswith('127.'):
                netloc = f"{lan_ip}:{parsed.port}" if parsed.port else lan_ip
                return urlunparse(parsed._replace(netloc=netloc))
        except Exception:
            pass
    return reset_url


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        identifier = (request.form.get('identifier') or request.form.get('email') or '').strip()
        if not identifier:
            flash('Please enter your registered Email, Student ID, or USN.', 'warning')
            return render_template('auth/forgot_password.html')

        user = None
        # Try matching by email (case-insensitive)
        if '@' in identifier:
            user = User.query.filter(func.lower(User.email) == identifier.lower()).first()
        else:
            norm_id = identifier.upper()
            # Try matching by student ID or USN
            student = StudentProfile.query.filter(
                (func.upper(StudentProfile.student_id) == norm_id) |
                ((StudentProfile.usn != None) & (func.upper(StudentProfile.usn) == norm_id))
            ).first()
            if student:
                user = student.user
            else:
                # Try matching by employee ID
                emp = EmployeeProfile.query.filter(func.upper(EmployeeProfile.employee_id) == norm_id).first()
                if emp:
                    user = emp.user

        if user:
            token = _create_single_use_reset_token(user)
            reset_url = _build_reset_url(token)

            ok, detail, masked_chat = TelegramService.send_password_reset_link(user, reset_url)
            if ok:
                AuditService.log_action(user.id, 'Password Reset Sent to Telegram', 'Authentication', record_id=user.email)
                flash('Password reset link sent to your HostelHive In/Out Telegram bot. Check Telegram to complete your password reset.', 'success')
                return render_template(
                    'auth/forgot_password.html',
                    sent_via_telegram=True,
                    masked_chat=masked_chat,
                    target_user=user,
                    success=True
                )
            else:
                AuditService.log_action(user.id, 'Password Reset Telegram Delivery Failed', 'Authentication', record_id=user.email)
                flash(f'Could not send reset link via Telegram In/Out bot: {detail}', 'danger')
                return render_template('auth/forgot_password.html', identifier=identifier, telegram_error=detail)
        else:
            flash(f"No registered account found matching '{identifier}'. Please check your input or register.", 'danger')
            return render_template('auth/forgot_password.html', identifier=identifier)

    return render_template('auth/forgot_password.html')


@auth_bp.route('/change-password', methods=['POST'])
@login_required
def request_password_change():
    """Sends a 1-hour single-use password reset link for the logged-in user directly to the In/Out Telegram Bot."""
    token = _create_single_use_reset_token(current_user)
    reset_url = _build_reset_url(token)

    ok, detail, masked_chat = TelegramService.send_password_reset_link(current_user, reset_url)
    if ok:
        AuditService.log_action(current_user.id, 'Password Change Link Sent to Telegram', 'Authentication', record_id=current_user.email)
        flash(f'Password reset link sent to HostelHive In/Out Telegram Bot ({masked_chat}). Open Telegram to update your password.', 'success')
    else:
        AuditService.log_action(current_user.id, 'Password Change Telegram Delivery Failed', 'Authentication', record_id=current_user.email)
        flash(f'Could not send password reset link to Telegram: {detail}', 'danger')

    if current_user.role == 'warden':
        return redirect(url_for('warden.dashboard'))
    elif current_user.role == 'employee':
        return redirect(url_for('employee.dashboard'))
    elif current_user.role == 'parent':
        return redirect(url_for('parent.dashboard'))
    elif current_user.role in ('founder', 'superadmin'):
        return redirect(url_for('founder.dashboard'))
    return redirect(url_for('student.profile'))

@auth_bp.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    serializer = URLSafeTimedSerializer(current_app.config['SECRET_KEY'], salt='password-reset-salt')
    try:
        payload = serializer.loads(token, max_age=3600) # Valid for 1 hour
    except SignatureExpired:
        flash('The password reset link has expired (valid for 1 hour). Please request a new link.', 'danger')
        return redirect(url_for('auth.forgot_password'))
    except BadSignature:
        flash('The password reset link is invalid. Please request a new link.', 'danger')
        return redirect(url_for('auth.forgot_password'))
    except Exception:
        flash('Could not verify password reset link. Please try again.', 'danger')
        return redirect(url_for('auth.forgot_password'))

    if isinstance(payload, dict):
        email = payload.get('email')
        token_sig = payload.get('sig')
    else:
        email = payload
        token_sig = None

    user = User.query.filter_by(email=email).first()
    if not user or (token_sig and token_sig != _password_sig(user)):
        flash('This password reset link is invalid or has already been used. Please request a new link.', 'danger')
        return redirect(url_for('auth.forgot_password'))

    if request.method == 'POST':
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not new_password or not confirm_password:
            flash('Please enter and confirm your new password.', 'warning')
            return render_template('auth/reset_password.html', token=token, user=user)

        pw_ok, pw_err = validate_password_strength(new_password)
        if not pw_ok:
            flash(pw_err, 'warning')
            return render_template('auth/reset_password.html', token=token, user=user)

        if new_password != confirm_password:
            flash('Passwords do not match. Please ensure both fields are identical.', 'danger')
            return render_template('auth/reset_password.html', token=token, user=user)

        user.set_password(new_password)
        db.session.commit()

        AuditService.log_action(user.id, 'Password Reset Completed', 'Authentication', record_id=user.email)
        flash('Your password has been successfully updated! You can now sign in with your new credentials.', 'success')

        if user.role == 'warden':
            return redirect(url_for('auth.warden_login'))
        elif user.role == 'employee':
            return redirect(url_for('auth.employee_login'))
        elif user.role == 'parent':
            return redirect(url_for('auth.parent_login'))
        elif user.role in ('founder', 'superadmin'):
            return redirect(url_for('founder.login'))
        else:
            return redirect(url_for('auth.student_login'))

    return render_template('auth/reset_password.html', token=token, user=user)

@auth_bp.route('/logout')
def logout():
    role = None
    if current_user.is_authenticated:
        role = getattr(current_user, 'role', None)
        try:
            AuditService.log_action(current_user.id, f"{role.capitalize() if role else 'User'} Logged Out", 'Authentication')
        except Exception:
            pass
        logout_user()
    session.clear()
    flash('You have been logged out successfully. Choose a portal to sign in or return home.', 'info')
    
    # Destination support
    to = request.args.get('to')
    if to == 'warden':
        return redirect(url_for('auth.warden_login'))
    elif to == 'employee':
        return redirect(url_for('auth.employee_login'))
    elif to == 'student':
        return redirect(url_for('auth.student_login'))
    elif to == 'founder':
        return redirect(url_for('founder.login'))
    return redirect(url_for('landing.index'))
