import json
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app.extensions import db, login_manager

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False) # 'founder', 'superadmin', 'warden', 'employee', 'student', 'parent'
    is_active_account = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    student_profile = db.relationship('StudentProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    employee_profile = db.relationship('EmployeeProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    parent_contact = db.relationship('ParentContact', backref='user', uselist=False, foreign_keys='ParentContact.user_id')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    audit_logs = db.relationship('AuditLog', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
        
    @property
    def is_active(self):
        # Override Flask-Login is_active to check account activation
        return self.is_active_account

    @property
    def is_founder(self):
        return self.role in ['founder', 'superadmin']

    @property
    def is_warden(self):
        return self.role == 'warden'

    @property
    def is_employee(self):
        return self.role == 'employee'

    @property
    def is_student(self):
        return self.role == 'student'

    @property
    def is_parent(self):
        return self.role == 'parent'
        
    def __repr__(self):
        return f'<User {self.email} ({self.role})>'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Hostel(db.Model):
    __tablename__ = 'hostels'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False) # Krishna, Tunga, Bhadra, Sharavathi
    code = db.Column(db.String(10), unique=True, nullable=False)
    description = db.Column(db.String(255))
    capacity = db.Column(db.Integer, default=200)
    warden_name = db.Column(db.String(100))
    contact_number = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    students = db.relationship('StudentProfile', backref='hostel', lazy='dynamic')
    complaints = db.relationship('Complaint', backref='hostel', lazy='dynamic')
    staff_contacts = db.relationship('StaffContact', backref='hostel', lazy='dynamic')
    
    def __repr__(self):
        return f'<Hostel {self.name}>'

class Branch(db.Model):
    __tablename__ = 'branches'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(15), unique=True, nullable=False) # CSE, ISE, ECE, EEE, ME, CV, AIML, AI&DS, Other
    name = db.Column(db.String(100), nullable=False)
    
    students = db.relationship('StudentProfile', backref='branch', lazy='dynamic')
    
    def __repr__(self):
        return f'<Branch {self.code}>'

class StudentProfile(db.Model):
    __tablename__ = 'student_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False)
    student_id = db.Column(db.String(20), unique=True, nullable=False, index=True) # e.g. STU-2026-001
    usn = db.Column(db.String(30), unique=True, nullable=True, index=True) # Optional USN
    full_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    room_number = db.Column(db.String(20), nullable=False)
    branch_id = db.Column(db.Integer, db.ForeignKey('branches.id'), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=False)
    year_of_study = db.Column(db.Integer, default=1) # 1, 2, 3, 4
    approval_status = db.Column(db.String(20), default='pending') # 'pending', 'approved', 'rejected'
    rejection_reason = db.Column(db.Text, nullable=True)
    current_movement_status = db.Column(db.String(20), default='INSIDE') # 'INSIDE', 'OUTSIDE'
    profile_photo = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    parent_contacts = db.relationship('ParentContact', backref='student', lazy='dynamic', cascade='all, delete-orphan')
    complaints = db.relationship('Complaint', backref='student', lazy='dynamic')
    movements = db.relationship('StudentMovement', backref='student', lazy='dynamic')
    lost_found_items = db.relationship('LostFoundItem', backref='student', lazy='dynamic')
    mess_feedbacks = db.relationship('MessFeedback', backref='student', lazy='dynamic')
    
    def __repr__(self):
        return f'<StudentProfile {self.student_id} - {self.full_name}>'

class ParentContact(db.Model):
    __tablename__ = 'parent_contacts'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), unique=True, nullable=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id', ondelete='CASCADE'), nullable=False)
    parent_name = db.Column(db.String(100), nullable=False)
    parent_phone = db.Column(db.String(20), nullable=False)
    telegram_chat_id = db.Column(db.String(50), nullable=True) # Telegram Chat ID (numeric or @username)
    telegram_setup_required = db.Column(db.Boolean, default=False, nullable=False) # Only True once for newly registered students
    relationship = db.Column(db.String(50), default='Father') # Father, Mother, Guardian
    emergency_contact = db.Column(db.String(20), nullable=True)
    is_verified = db.Column(db.Boolean, default=False)
    verified_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    verified_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class EmployeeProfile(db.Model):
    __tablename__ = 'employee_profiles'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), unique=True, nullable=True)
    employee_id = db.Column(db.String(20), unique=True, nullable=False, index=True) # EMP-2026-001
    full_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    designation = db.Column(db.String(100), nullable=False) # Electrician, Plumber, Room Keeper, Ward Boy, etc.
    educational_qualification = db.Column(db.String(150), nullable=True) # ITI Electrical, Diploma, High School
    technical_qualification = db.Column(db.String(150), nullable=True) # Wireman License, Plumbing Cert
    skills = db.Column(db.Text, nullable=True) # JSON or comma-separated list of skills
    certifications = db.Column(db.Text, nullable=True)
    work_experience_years = db.Column(db.Float, default=1.0)
    specialization = db.Column(db.String(100), nullable=False) # Electrician, Plumber, Wi-Fi, Carpenter, Housekeeping, General
    assigned_hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=True)
    responsibilities = db.Column(db.Text, nullable=True)
    current_workload = db.Column(db.Integer, default=0) # Number of active open tasks
    is_available = db.Column(db.Boolean, default=True)
    is_login_enabled = db.Column(db.Boolean, default=True)
    is_contact_only = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='active') # 'active', 'inactive'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    assigned_hostel = db.relationship('Hostel', foreign_keys=[assigned_hostel_id])
    assigned_complaints = db.relationship('Complaint', backref='assigned_employee', lazy='dynamic')
    assigned_tasks = db.relationship('Task', backref='assigned_employee', lazy='dynamic')
    
    def __repr__(self):
        return f'<EmployeeProfile {self.employee_id} - {self.full_name} ({self.specialization})>'

class StaffContact(db.Model):
    """Hostel-Wise Staff Contact Directory (Room Keepers, Ward Boys, Maintenance Staff)"""
    __tablename__ = 'staff_contacts'
    
    id = db.Column(db.Integer, primary_key=True)
    employee_profile_id = db.Column(db.Integer, db.ForeignKey('employee_profiles.id', ondelete='SET NULL'), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    designation = db.Column(db.String(100), nullable=False) # Room Keeper, Ward Boy, Electrician, Plumber, Supervisor
    phone_number = db.Column(db.String(20), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=False)
    duty_timing = db.Column(db.String(100), default='8:00 AM - 5:00 PM')
    assigned_block = db.Column(db.String(100), default='All Floors / Blocks')
    is_emergency = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    employee_profile = db.relationship('EmployeeProfile', backref='staff_contacts')

class ComplaintIncidentGroup(db.Model):
    """Grouping of multiple duplicate complaints representing a common incident"""
    __tablename__ = 'complaint_incident_groups'
    
    id = db.Column(db.Integer, primary_key=True)
    incident_title = db.Column(db.String(200), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    complaints = db.relationship('Complaint', backref='incident_group', lazy='dynamic')

class Complaint(db.Model):
    __tablename__ = 'complaints'
    
    id = db.Column(db.Integer, primary_key=True)
    complaint_code = db.Column(db.String(30), unique=True, nullable=False, index=True) # CMP-2026-0001
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id'), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=False)
    room_number = db.Column(db.String(20), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(255), nullable=True)
    
    # AI Prioritization & Authenticity Verification
    ai_priority = db.Column(db.String(30), default='Medium Priority') # Highest Priority, Medium Priority, Low Priority
    ai_priority_reason = db.Column(db.Text, nullable=True)
    final_priority = db.Column(db.String(30), default='Medium Priority')
    priority_overridden_by_warden = db.Column(db.Boolean, default=False)
    
    # AI Authenticity Detection & Warden Verification
    ai_authenticity = db.Column(db.String(30), default='Likely Genuine') # Likely Genuine, Needs Verification, Potentially Suspicious
    ai_authenticity_reason = db.Column(db.Text, nullable=True)
    verification_status = db.Column(db.String(30), default='Not Required') # Not Required, Pending Verification, Approved, Declined, Needs Info, Physical Inspection
    warden_decision = db.Column(db.String(30), nullable=True) # Approved, Declined, Request More Info, Needs Physical Inspection
    warden_decision_remarks = db.Column(db.Text, nullable=True)
    verified_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    verification_timestamp = db.Column(db.DateTime, nullable=True)
    
    # Status & Assignment
    status = db.Column(db.String(30), default='Submitted') # Submitted, AI Analysis Completed, Pending Warden Verification, Approved, Declined, Assigned, In Progress, Resolved, Reopened
    assigned_employee_id = db.Column(db.Integer, db.ForeignKey('employee_profiles.id', ondelete='SET NULL'), nullable=True)
    deadline_hours = db.Column(db.Integer, default=48)
    deadline_at = db.Column(db.DateTime, nullable=True)
    is_overdue = db.Column(db.Boolean, default=False)
    
    # Resolution & Feedback
    resolution_remarks = db.Column(db.Text, nullable=True)
    resolution_image_url = db.Column(db.String(255), nullable=True)
    student_rating = db.Column(db.Integer, nullable=True) # 1 - 5
    student_feedback = db.Column(db.Text, nullable=True)
    
    incident_group_id = db.Column(db.Integer, db.ForeignKey('complaint_incident_groups.id', ondelete='SET NULL'), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    status_history = db.relationship('ComplaintStatusHistory', backref='complaint', lazy='dynamic', cascade='all, delete-orphan')
    tasks = db.relationship('Task', backref='related_complaint', lazy='dynamic')
    verified_by_warden = db.relationship('User', foreign_keys=[verified_by_warden_id])
    
    def check_overdue(self):
        if self.deadline_at and self.status not in ['Resolved', 'Rejected']:
            self.is_overdue = datetime.utcnow() > self.deadline_at
        else:
            self.is_overdue = False
        return self.is_overdue

    def get_ai_recommended_employee(self):
        """AI assistant recommendation: analyzes complaint category, title, description to suggest suitable employee."""
        employees = EmployeeProfile.query.filter_by(status='active').all()
        if not employees:
            return None
            
        text = f"{self.category or ''} {self.title or ''} {self.description or ''}".lower()
        
        # 1. Electrical
        if any(k in text for k in ['electric', 'light', 'fan', 'bulb', 'wire', 'switch', 'socket', 'power', 'geyser', 'heater', 'spark', 'current', 'mcb', 'fuse', 'voltage', 'circuit']):
            for e in employees:
                if 'electric' in (e.specialization or '').lower() or 'electric' in (e.designation or '').lower():
                    return e
                    
        # 2. Plumbing
        if any(k in text for k in ['plumb', 'pipe', 'tap', 'leak', 'drain', 'flush', 'water', 'basin', 'faucet', 'clog', 'sewage', 'tank', 'shower', 'sink']):
            for e in employees:
                if 'plumb' in (e.specialization or '').lower() or 'plumb' in (e.designation or '').lower():
                    return e
                    
        # 3. Wi-Fi / Networking
        if any(k in text for k in ['wifi', 'wi-fi', 'internet', 'network', 'lan', 'router', 'cable', 'speed', 'ethernet', 'connection']):
            for e in employees:
                if 'wi-fi' in (e.specialization or '').lower() or 'network' in (e.specialization or '').lower():
                    return e
                    
        # 4. Carpentry / Furniture
        if any(k in text for k in ['carpenter', 'door', 'lock', 'window', 'cupboard', 'desk', 'bed', 'chair', 'table', 'hinge', 'latch', 'wood', 'furniture']):
            for e in employees:
                if 'carpenter' in (e.specialization or '').lower() or 'carpenter' in (e.designation or '').lower():
                    return e
                    
        # 5. Cleaning / Housekeeping / Room
        if any(k in text for k in ['clean', 'dust', 'sweep', 'garbage', 'trash', 'room keeper', 'ward boy', 'dirt', 'stain', 'pest', 'mosquito']):
            for e in employees:
                if 'housekeeping' in (e.specialization or '').lower() or 'keeper' in (e.designation or '').lower():
                    return e
                    
        return min(employees, key=lambda emp: emp.current_workload)

class ComplaintStatusHistory(db.Model):
    __tablename__ = 'complaint_status_history'
    
    id = db.Column(db.Integer, primary_key=True)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id', ondelete='CASCADE'), nullable=False)
    old_status = db.Column(db.String(30))
    new_status = db.Column(db.String(30), nullable=False)
    updated_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    remarks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    updated_by_user = db.relationship('User', foreign_keys=[updated_by_user_id])

class ComplaintDuplicateSuggestion(db.Model):
    __tablename__ = 'complaint_duplicate_suggestions'
    
    id = db.Column(db.Integer, primary_key=True)
    primary_complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id', ondelete='CASCADE'), nullable=False)
    duplicate_complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id', ondelete='CASCADE'), nullable=False)
    similarity_score = db.Column(db.Float, default=0.0) # 0.0 to 1.0
    matching_reasons = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='suggested') # 'suggested', 'linked', 'dismissed'
    reviewed_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    primary_complaint = db.relationship('Complaint', foreign_keys=[primary_complaint_id])
    duplicate_complaint = db.relationship('Complaint', foreign_keys=[duplicate_complaint_id])

class StudentMovement(db.Model):
    __tablename__ = 'student_movements'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id', ondelete='CASCADE'), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=False)
    destination = db.Column(db.String(150), nullable=False)
    reason = db.Column(db.String(255), nullable=False)
    expected_return_at = db.Column(db.DateTime, nullable=False)
    actual_exit_at = db.Column(db.DateTime, default=datetime.now)
    actual_return_at = db.Column(db.DateTime, nullable=True)
    movement_type = db.Column(db.String(30), default='regular_outing') # 'regular_outing', 'overnight_leave'
    approval_status = db.Column(db.String(20), default='approved') # 'approved', 'pending_approval', 'rejected'
    is_active = db.Column(db.Boolean, default=True) # True while student is outside
    is_overdue = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    hostel = db.relationship('Hostel', foreign_keys=[hostel_id], backref=db.backref('movements', lazy='dynamic'))
    notification_logs = db.relationship('MovementNotificationLog', backref='movement', lazy='dynamic', cascade='all, delete-orphan')

class MovementNotificationLog(db.Model):
    __tablename__ = 'movement_notification_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    movement_id = db.Column(db.Integer, db.ForeignKey('student_movements.id', ondelete='CASCADE'), nullable=False)
    recipient_phone = db.Column(db.String(20), nullable=False)
    message_type = db.Column(db.String(20), default='exit_sms') # 'exit_sms', 'return_sms'
    message_body = db.Column(db.Text, nullable=False)
    gateway_provider = db.Column(db.String(20), default='demo') # 'demo', 'twilio', 'msg91'
    gateway_message_id = db.Column(db.String(100), nullable=True)
    delivery_status = db.Column(db.String(20), default='SENT') # 'SENT', 'DELIVERED', 'FAILED', 'DEMO_LOGGED'
    error_message = db.Column(db.Text, nullable=True)
    sent_at = db.Column(db.DateTime, default=datetime.now)

class LostFoundItem(db.Model):
    __tablename__ = 'lost_found_items'
    
    id = db.Column(db.Integer, primary_key=True)
    report_type = db.Column(db.String(10), nullable=False) # 'lost' or 'found'
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id', ondelete='CASCADE'), nullable=False)
    item_name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(255), nullable=True)
    location = db.Column(db.String(150), nullable=False) # Last seen / found location
    event_date = db.Column(db.Date, nullable=False)
    color = db.Column(db.String(50), nullable=True)
    brand = db.Column(db.String(80), nullable=True)
    distinguishing_marks = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='open') # 'open', 'matched', 'returned', 'closed'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    ai_analysis = db.relationship('LostFoundAiAnalysis', backref='item', uselist=False, cascade='all, delete-orphan')

class LostFoundAiAnalysis(db.Model):
    __tablename__ = 'lost_found_ai_analysis'
    
    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('lost_found_items.id', ondelete='CASCADE'), unique=True, nullable=False)
    detected_object_type = db.Column(db.String(100), nullable=True)
    detected_category = db.Column(db.String(50), nullable=True)
    detected_color = db.Column(db.String(50), nullable=True)
    detected_brand = db.Column(db.String(80), nullable=True)
    detected_shape = db.Column(db.String(50), nullable=True)
    detected_text = db.Column(db.Text, nullable=True)
    features_summary = db.Column(db.Text, nullable=True)
    raw_ai_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class LostFoundMatch(db.Model):
    __tablename__ = 'lost_found_matches'
    
    id = db.Column(db.Integer, primary_key=True)
    lost_item_id = db.Column(db.Integer, db.ForeignKey('lost_found_items.id', ondelete='CASCADE'), nullable=False)
    found_item_id = db.Column(db.Integer, db.ForeignKey('lost_found_items.id', ondelete='CASCADE'), nullable=False)
    match_confidence = db.Column(db.String(30), default='Possible Match') # 'Strong Match', 'Possible Match', 'Low Confidence'
    match_score = db.Column(db.Float, default=0.0) # 0.0 - 100.0
    matching_reasons = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='suggested') # 'suggested', 'verified', 'rejected', 'handed_over'
    verified_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    lost_item = db.relationship('LostFoundItem', foreign_keys=[lost_item_id])
    found_item = db.relationship('LostFoundItem', foreign_keys=[found_item_id])

class MessMenu(db.Model):
    __tablename__ = 'mess_menus'
    
    id = db.Column(db.Integer, primary_key=True)
    week_start_date = db.Column(db.Date, nullable=False)
    week_end_date = db.Column(db.Date, nullable=False)
    is_published = db.Column(db.Boolean, default=True)
    published_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('MessMenuItem', backref='menu', lazy='dynamic', cascade='all, delete-orphan')

class MessMenuItem(db.Model):
    __tablename__ = 'mess_menu_items'
    
    id = db.Column(db.Integer, primary_key=True)
    menu_id = db.Column(db.Integer, db.ForeignKey('mess_menus.id', ondelete='CASCADE'), nullable=False)
    day_of_week = db.Column(db.String(15), nullable=False) # Monday, Tuesday, Wednesday, Thursday, Friday, Saturday, Sunday
    meal_type = db.Column(db.String(20), nullable=False) # Breakfast, Lunch, Evening Snacks, Dinner
    items_text = db.Column(db.Text, nullable=False) # e.g. "Idli, Vada, Sambar, Chutney, Tea/Coffee"
    timing_text = db.Column(db.String(50), default='') # e.g. "7:30 AM - 9:30 AM"
    is_special = db.Column(db.Boolean, default=False)
    notes = db.Column(db.String(255), default='')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class MessMenuHistory(db.Model):
    __tablename__ = 'mess_menu_history'
    
    id = db.Column(db.Integer, primary_key=True)
    menu_id = db.Column(db.Integer, db.ForeignKey('mess_menus.id', ondelete='CASCADE'), nullable=False)
    changed_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    change_description = db.Column(db.String(255), nullable=False)
    previous_data_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MessFeedback(db.Model):
    __tablename__ = 'mess_feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student_profiles.id', ondelete='CASCADE'), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=False)
    meal_date = db.Column(db.Date, nullable=False)
    meal_type = db.Column(db.String(20), nullable=False) # Breakfast, Lunch, Evening Snacks, Dinner
    rating = db.Column(db.Integer, nullable=False) # 1 - 5 stars
    category = db.Column(db.String(50), default='taste') # taste, quality, quantity, hygiene, undercooked, missing_items, service, other
    comments = db.Column(db.Text, nullable=True)
    is_addressed = db.Column(db.Boolean, default=False)
    warden_response = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MessFeedbackAiReport(db.Model):
    __tablename__ = 'mess_feedback_ai_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    period_type = db.Column(db.String(20), default='weekly') # daily, weekly, monthly, custom
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    total_feedbacks_analyzed = db.Column(db.Integer, default=0)
    average_rating = db.Column(db.Float, default=0.0)
    meal_wise_performance_json = db.Column(db.Text, nullable=True)
    key_observations_json = db.Column(db.Text, nullable=True)
    hygiene_alerts_json = db.Column(db.Text, nullable=True)
    ai_recommendations = db.Column(db.Text, nullable=True)
    raw_ai_report = db.Column(db.Text, nullable=True)
    generated_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Task(db.Model):
    __tablename__ = 'tasks'
    
    id = db.Column(db.Integer, primary_key=True)
    task_code = db.Column(db.String(30), unique=True, nullable=False, index=True) # TSK-2026-0001
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    complaint_id = db.Column(db.Integer, db.ForeignKey('complaints.id', ondelete='SET NULL'), nullable=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee_profiles.id', ondelete='CASCADE'), nullable=False)
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=False)
    priority = db.Column(db.String(30), default='Medium Priority')
    status = db.Column(db.String(20), default='Assigned') # Assigned, Accepted, In Progress, Completed, Verified
    deadline_at = db.Column(db.DateTime, nullable=True)
    completion_image_url = db.Column(db.String(255), nullable=True)
    completion_remarks = db.Column(db.Text, nullable=True)
    created_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    verified_at = db.Column(db.DateTime, nullable=True)
    
    hostel = db.relationship('Hostel', foreign_keys=[hostel_id])
    updates = db.relationship('TaskUpdate', backref='task', lazy='dynamic', cascade='all, delete-orphan')

class TaskUpdate(db.Model):
    __tablename__ = 'task_updates'
    
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id', ondelete='CASCADE'), nullable=False)
    updated_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    status = db.Column(db.String(30), nullable=False)
    remarks = db.Column(db.Text, nullable=True)
    image_url = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Announcement(db.Model):
    __tablename__ = 'announcements'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='General') # General, Mess, Maintenance, Events, Emergency
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=True) # Null for all hostels
    publication_date = db.Column(db.Date, default=datetime.utcnow().date)
    expiry_date = db.Column(db.Date, nullable=True)
    attachment_url = db.Column(db.String(255), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    hostel = db.relationship('Hostel', foreign_keys=[hostel_id])

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(30), default='general') # registration, complaint, movement, mess, match, announcement, task
    link_url = db.Column(db.String(255), default='')
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AiWardenReport(db.Model):
    __tablename__ = 'ai_warden_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    report_title = db.Column(db.String(200), nullable=False)
    period_type = db.Column(db.String(30), default='Weekly') # Daily, Weekly, Monthly, Custom
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    metrics_summary_json = db.Column(db.Text, nullable=True)
    ai_report_markdown = db.Column(db.Text, nullable=False)
    recommendations_json = db.Column(db.Text, nullable=True)
    created_by_warden_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MaintenanceInsight(db.Model):
    """Predictive Maintenance trend records"""
    __tablename__ = 'maintenance_insights'
    
    id = db.Column(db.Integer, primary_key=True)
    hostel_id = db.Column(db.Integer, db.ForeignKey('hostels.id'), nullable=False)
    equipment_name = db.Column(db.String(120), nullable=False) # e.g. "Main Water Pump Unit 2", "Corridor Wiring Panel B"
    category = db.Column(db.String(50), nullable=False) # Water Supply, Electricity, Plumbing
    incident_count = db.Column(db.Integer, default=1)
    risk_level = db.Column(db.String(30), default='Moderate') # Low, Moderate, High, Critical
    observation_summary = db.Column(db.Text, nullable=False)
    preventive_recommendation = db.Column(db.Text, nullable=False)
    is_actioned = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    hostel = db.relationship('Hostel', foreign_keys=[hostel_id])

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    module = db.Column(db.String(50), nullable=False)
    record_id = db.Column(db.String(50), nullable=True)
    previous_value = db.Column(db.Text, nullable=True)
    new_value = db.Column(db.Text, nullable=True)
    ip_address = db.Column(db.String(50), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AiInteractionLog(db.Model):
    __tablename__ = 'ai_interaction_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True)
    service_name = db.Column(db.String(50), nullable=False)
    prompt_preview = db.Column(db.Text, nullable=True)
    model_used = db.Column(db.String(50), default='gemini-1.5-flash')
    is_fallback = db.Column(db.Boolean, default=False)
    response_preview = db.Column(db.Text, nullable=True)
    latency_ms = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SystemSetting(db.Model):
    """Global system configuration managed by Founder / Super Admin."""
    __tablename__ = 'system_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    setting_key = db.Column(db.String(60), unique=True, nullable=False, index=True)
    setting_value = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(40), default='general') # general, sms, ai, hostel, security
    description = db.Column(db.String(255), nullable=True)
    updated_by_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    updated_by = db.relationship('User', foreign_keys=[updated_by_user_id])

class AiModuleSetting(db.Model):
    """Founder AI Control Center individual module toggles and monitoring."""
    __tablename__ = 'ai_module_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    module_code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    display_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    is_enabled = db.Column(db.Boolean, default=True)
    model_override = db.Column(db.String(50), default='gemini-3.8-flash')
    total_invocations = db.Column(db.Integer, default=0)
    total_fallbacks = db.Column(db.Integer, default=0)
    last_invoked_at = db.Column(db.DateTime, nullable=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
