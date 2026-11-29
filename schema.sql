-- ==============================================================================
-- HOSTELHIVE - MYSQL 8 RELATIONAL DATABASE SCHEMA
-- Smart Management. Better Living.
-- ==============================================================================

CREATE DATABASE IF NOT EXISTS hostelhive_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hostelhive_db;

SET FOREIGN_KEY_CHECKS = 0;

-- 1. HOSTELS TABLE (Mandatory: Exactly Krishna, Tunga, Bhadra, Sharavathi)
DROP TABLE IF EXISTS hostels;
CREATE TABLE hostels (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    code VARCHAR(10) NOT NULL UNIQUE,
    description VARCHAR(255),
    capacity INT DEFAULT 200,
    warden_name VARCHAR(100),
    contact_number VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. BRANCHES TABLE
DROP TABLE IF EXISTS branches;
CREATE TABLE branches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    code VARCHAR(15) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. USERS TABLE
DROP TABLE IF EXISTS users;
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL, -- 'student', 'warden', 'employee'
    is_active_account BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_email (email),
    INDEX idx_user_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. STUDENT PROFILES TABLE
DROP TABLE IF EXISTS student_profiles;
CREATE TABLE student_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    student_id VARCHAR(20) NOT NULL UNIQUE, -- e.g. STU-2026-001 (Internal unique ID)
    usn VARCHAR(30) UNIQUE NULL,            -- Optional USN
    full_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    room_number VARCHAR(20) NOT NULL,
    branch_id INT NOT NULL,
    hostel_id INT NOT NULL,
    year_of_study INT DEFAULT 1,
    approval_status VARCHAR(20) DEFAULT 'pending', -- 'pending', 'approved', 'rejected'
    rejection_reason TEXT NULL,
    current_movement_status VARCHAR(20) DEFAULT 'INSIDE', -- 'INSIDE', 'OUTSIDE'
    profile_photo VARCHAR(255) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (branch_id) REFERENCES branches(id),
    FOREIGN KEY (hostel_id) REFERENCES hostels(id),
    INDEX idx_stu_id (student_id),
    INDEX idx_stu_usn (usn),
    INDEX idx_stu_status (approval_status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. PARENT CONTACTS TABLE (Collected post-registration, verified by warden)
DROP TABLE IF EXISTS parent_contacts;
CREATE TABLE parent_contacts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    parent_name VARCHAR(100) NOT NULL,
    parent_phone VARCHAR(20) NOT NULL,
    telegram_chat_id VARCHAR(50) NULL,
    relationship VARCHAR(50) DEFAULT 'Father',
    emergency_contact VARCHAR(20) NULL,
    is_verified BOOLEAN DEFAULT FALSE,
    verified_by_warden_id INT NULL,
    verified_at DATETIME NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (verified_by_warden_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_parent_phone (parent_phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. EMPLOYEE PROFILES TABLE
DROP TABLE IF EXISTS employee_profiles;
CREATE TABLE employee_profiles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT UNIQUE NULL,
    employee_id VARCHAR(20) NOT NULL UNIQUE,
    full_name VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    email VARCHAR(120) NULL,
    designation VARCHAR(100) NOT NULL,
    educational_qualification VARCHAR(150) NULL,
    technical_qualification VARCHAR(150) NULL,
    skills TEXT NULL,
    certifications TEXT NULL,
    work_experience_years FLOAT DEFAULT 1.0,
    specialization VARCHAR(100) NOT NULL,
    assigned_hostel_id INT NULL,
    responsibilities TEXT NULL,
    current_workload INT DEFAULT 0,
    is_available BOOLEAN DEFAULT TRUE,
    is_login_enabled BOOLEAN DEFAULT TRUE,
    is_contact_only BOOLEAN DEFAULT FALSE,
    status VARCHAR(20) DEFAULT 'active',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (assigned_hostel_id) REFERENCES hostels(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. STAFF CONTACTS TABLE (Directory for Room Keepers, Ward Boys, Maintenance)
DROP TABLE IF EXISTS staff_contacts;
CREATE TABLE staff_contacts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    employee_profile_id INT NULL,
    name VARCHAR(100) NOT NULL,
    designation VARCHAR(100) NOT NULL,
    phone_number VARCHAR(20) NOT NULL,
    hostel_id INT NOT NULL,
    duty_timing VARCHAR(100) DEFAULT '8:00 AM - 5:00 PM',
    assigned_block VARCHAR(100) DEFAULT 'All Floors / Blocks',
    is_emergency BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_profile_id) REFERENCES employee_profiles(id) ON DELETE SET NULL,
    FOREIGN KEY (hostel_id) REFERENCES hostels(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. COMPLAINT INCIDENT GROUPS
DROP TABLE IF EXISTS complaint_incident_groups;
CREATE TABLE complaint_incident_groups (
    id INT AUTO_INCREMENT PRIMARY KEY,
    incident_title VARCHAR(200) NOT NULL,
    hostel_id INT NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_by_warden_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hostel_id) REFERENCES hostels(id),
    FOREIGN KEY (created_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 9. COMPLAINTS TABLE
DROP TABLE IF EXISTS complaints;
CREATE TABLE complaints (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_code VARCHAR(30) NOT NULL UNIQUE,
    student_id INT NOT NULL,
    hostel_id INT NOT NULL,
    room_number VARCHAR(20) NOT NULL,
    category VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    image_url VARCHAR(255) NULL,
    ai_priority VARCHAR(30) DEFAULT 'Medium Priority',
    ai_priority_reason TEXT NULL,
    final_priority VARCHAR(30) DEFAULT 'Medium Priority',
    priority_overridden_by_warden BOOLEAN DEFAULT FALSE,
    ai_authenticity VARCHAR(30) DEFAULT 'Likely Genuine',
    ai_authenticity_reason TEXT NULL,
    verification_status VARCHAR(30) DEFAULT 'Not Required',
    warden_decision VARCHAR(30) NULL,
    warden_decision_remarks TEXT NULL,
    verified_by_warden_id INT NULL,
    verification_timestamp DATETIME NULL,
    status VARCHAR(30) DEFAULT 'Submitted',
    assigned_employee_id INT NULL,
    deadline_hours INT DEFAULT 48,
    deadline_at DATETIME NULL,
    is_overdue BOOLEAN DEFAULT FALSE,
    resolution_remarks TEXT NULL,
    resolution_image_url VARCHAR(255) NULL,
    student_rating INT NULL,
    student_feedback TEXT NULL,
    incident_group_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    resolved_at DATETIME NULL,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (hostel_id) REFERENCES hostels(id),
    FOREIGN KEY (assigned_employee_id) REFERENCES employee_profiles(id) ON DELETE SET NULL,
    FOREIGN KEY (incident_group_id) REFERENCES complaint_incident_groups(id) ON DELETE SET NULL,
    FOREIGN KEY (verified_by_warden_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_comp_code (complaint_code),
    INDEX idx_comp_status (status),
    INDEX idx_comp_priority (final_priority),
    INDEX idx_comp_authenticity (ai_authenticity)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 10. COMPLAINT STATUS HISTORY TABLE
DROP TABLE IF EXISTS complaint_status_history;
CREATE TABLE complaint_status_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    complaint_id INT NOT NULL,
    old_status VARCHAR(30),
    new_status VARCHAR(30) NOT NULL,
    updated_by_user_id INT NULL,
    remarks TEXT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (updated_by_user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 11. COMPLAINT DUPLICATE SUGGESTIONS TABLE
DROP TABLE IF EXISTS complaint_duplicate_suggestions;
CREATE TABLE complaint_duplicate_suggestions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    primary_complaint_id INT NOT NULL,
    duplicate_complaint_id INT NOT NULL,
    similarity_score FLOAT DEFAULT 0.0,
    matching_reasons TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'suggested',
    reviewed_by_warden_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (primary_complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (duplicate_complaint_id) REFERENCES complaints(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewed_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 12. STUDENT MOVEMENTS TABLE
DROP TABLE IF EXISTS student_movements;
CREATE TABLE student_movements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    hostel_id INT NOT NULL,
    destination VARCHAR(150) NOT NULL,
    reason VARCHAR(255) NOT NULL,
    expected_return_at DATETIME NOT NULL,
    actual_exit_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    actual_return_at DATETIME NULL,
    movement_type VARCHAR(30) DEFAULT 'regular_outing',
    approval_status VARCHAR(20) DEFAULT 'approved',
    is_active BOOLEAN DEFAULT TRUE,
    is_overdue BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (hostel_id) REFERENCES hostels(id),
    INDEX idx_mov_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 13. MOVEMENT NOTIFICATION LOGS TABLE
DROP TABLE IF EXISTS movement_notification_logs;
CREATE TABLE movement_notification_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    movement_id INT NOT NULL,
    recipient_phone VARCHAR(20) NOT NULL,
    message_type VARCHAR(20) DEFAULT 'exit_sms',
    message_body TEXT NOT NULL,
    gateway_provider VARCHAR(20) DEFAULT 'demo',
    gateway_message_id VARCHAR(100) NULL,
    delivery_status VARCHAR(20) DEFAULT 'SENT',
    error_message TEXT NULL,
    sent_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (movement_id) REFERENCES student_movements(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 14. LOST AND FOUND ITEMS TABLE
DROP TABLE IF EXISTS lost_found_items;
CREATE TABLE lost_found_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    report_type VARCHAR(10) NOT NULL, -- 'lost' or 'found'
    student_id INT NOT NULL,
    item_name VARCHAR(150) NOT NULL,
    category VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    image_url VARCHAR(255) NULL,
    location VARCHAR(150) NOT NULL,
    event_date DATE NOT NULL,
    color VARCHAR(50) NULL,
    brand VARCHAR(80) NULL,
    distinguishing_marks TEXT NULL,
    status VARCHAR(20) DEFAULT 'open',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 15. LOST FOUND AI ANALYSIS TABLE
DROP TABLE IF EXISTS lost_found_ai_analysis;
CREATE TABLE lost_found_ai_analysis (
    id INT AUTO_INCREMENT PRIMARY KEY,
    item_id INT NOT NULL UNIQUE,
    detected_object_type VARCHAR(100) NULL,
    detected_category VARCHAR(50) NULL,
    detected_color VARCHAR(50) NULL,
    detected_brand VARCHAR(80) NULL,
    detected_shape VARCHAR(50) NULL,
    detected_text TEXT NULL,
    features_summary TEXT NULL,
    raw_ai_json TEXT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (item_id) REFERENCES lost_found_items(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 16. LOST FOUND MATCHES TABLE
DROP TABLE IF EXISTS lost_found_matches;
CREATE TABLE lost_found_matches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    lost_item_id INT NOT NULL,
    found_item_id INT NOT NULL,
    match_confidence VARCHAR(30) DEFAULT 'Possible Match',
    match_score FLOAT DEFAULT 0.0,
    matching_reasons TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'suggested',
    verified_by_warden_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lost_item_id) REFERENCES lost_found_items(id) ON DELETE CASCADE,
    FOREIGN KEY (found_item_id) REFERENCES lost_found_items(id) ON DELETE CASCADE,
    FOREIGN KEY (verified_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 17. MESS MENUS TABLE
DROP TABLE IF EXISTS mess_menus;
CREATE TABLE mess_menus (
    id INT AUTO_INCREMENT PRIMARY KEY,
    week_start_date DATE NOT NULL,
    week_end_date DATE NOT NULL,
    is_published BOOLEAN DEFAULT TRUE,
    published_by_warden_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (published_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 18. MESS MENU ITEMS TABLE
DROP TABLE IF EXISTS mess_menu_items;
CREATE TABLE mess_menu_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    menu_id INT NOT NULL,
    day_of_week VARCHAR(15) NOT NULL, -- Monday - Sunday
    meal_type VARCHAR(20) NOT NULL,   -- Breakfast, Lunch, Evening Snacks, Dinner
    items_text TEXT NOT NULL,
    timing_text VARCHAR(50) DEFAULT '',
    is_special BOOLEAN DEFAULT FALSE,
    notes VARCHAR(255) DEFAULT '',
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (menu_id) REFERENCES mess_menus(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 19. MESS MENU HISTORY TABLE
DROP TABLE IF EXISTS mess_menu_history;
CREATE TABLE mess_menu_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    menu_id INT NOT NULL,
    changed_by_warden_id INT NULL,
    change_description VARCHAR(255) NOT NULL,
    previous_data_json TEXT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (menu_id) REFERENCES mess_menus(id) ON DELETE CASCADE,
    FOREIGN KEY (changed_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 20. MESS FEEDBACK TABLE
DROP TABLE IF EXISTS mess_feedback;
CREATE TABLE mess_feedback (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    hostel_id INT NOT NULL,
    meal_date DATE NOT NULL,
    meal_type VARCHAR(20) NOT NULL,
    rating INT NOT NULL, -- 1 to 5
    category VARCHAR(50) DEFAULT 'taste',
    comments TEXT NULL,
    is_addressed BOOLEAN DEFAULT FALSE,
    warden_response TEXT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES student_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (hostel_id) REFERENCES hostels(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 21. MESS FEEDBACK AI REPORTS TABLE
DROP TABLE IF EXISTS mess_feedback_ai_reports;
CREATE TABLE mess_feedback_ai_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    period_type VARCHAR(20) DEFAULT 'weekly',
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    total_feedbacks_analyzed INT DEFAULT 0,
    average_rating FLOAT DEFAULT 0.0,
    meal_wise_performance_json TEXT NULL,
    key_observations_json TEXT NULL,
    hygiene_alerts_json TEXT NULL,
    ai_recommendations TEXT NULL,
    raw_ai_report TEXT NULL,
    generated_by_warden_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (generated_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 22. TASKS TABLE
DROP TABLE IF EXISTS tasks;
CREATE TABLE tasks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_code VARCHAR(30) NOT NULL UNIQUE,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    complaint_id INT NULL,
    employee_id INT NOT NULL,
    hostel_id INT NOT NULL,
    priority VARCHAR(30) DEFAULT 'Medium Priority',
    status VARCHAR(20) DEFAULT 'Assigned', -- Assigned, Accepted, In Progress, Completed, Verified
    deadline_at DATETIME NULL,
    completion_image_url VARCHAR(255) NULL,
    completion_remarks TEXT NULL,
    created_by_warden_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME NULL,
    verified_at DATETIME NULL,
    FOREIGN KEY (complaint_id) REFERENCES complaints(id) ON DELETE SET NULL,
    FOREIGN KEY (employee_id) REFERENCES employee_profiles(id) ON DELETE CASCADE,
    FOREIGN KEY (hostel_id) REFERENCES hostels(id),
    FOREIGN KEY (created_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 23. TASK UPDATES TABLE
DROP TABLE IF EXISTS task_updates;
CREATE TABLE task_updates (
    id INT AUTO_INCREMENT PRIMARY KEY,
    task_id INT NOT NULL,
    updated_by_user_id INT NULL,
    status VARCHAR(30) NOT NULL,
    remarks TEXT NULL,
    image_url VARCHAR(255) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE,
    FOREIGN KEY (updated_by_user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 24. ANNOUNCEMENTS TABLE
DROP TABLE IF EXISTS announcements;
CREATE TABLE announcements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(50) DEFAULT 'General',
    hostel_id INT NULL,
    publication_date DATE NOT NULL,
    expiry_date DATE NULL,
    attachment_url VARCHAR(255) NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_by_warden_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hostel_id) REFERENCES hostels(id) ON DELETE SET NULL,
    FOREIGN KEY (created_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 25. NOTIFICATIONS TABLE
DROP TABLE IF EXISTS notifications;
CREATE TABLE notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(150) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(30) DEFAULT 'general',
    link_url VARCHAR(255) DEFAULT '',
    is_read BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 26. AI WARDEN REPORTS TABLE
DROP TABLE IF EXISTS ai_warden_reports;
CREATE TABLE ai_warden_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    report_title VARCHAR(200) NOT NULL,
    period_type VARCHAR(30) DEFAULT 'Weekly',
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    metrics_summary_json TEXT NULL,
    ai_report_markdown TEXT NOT NULL,
    recommendations_json TEXT NULL,
    created_by_warden_id INT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_warden_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 27. MAINTENANCE INSIGHTS TABLE
DROP TABLE IF EXISTS maintenance_insights;
CREATE TABLE maintenance_insights (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hostel_id INT NOT NULL,
    equipment_name VARCHAR(120) NOT NULL,
    category VARCHAR(50) NOT NULL,
    incident_count INT DEFAULT 1,
    risk_level VARCHAR(30) DEFAULT 'Moderate',
    observation_summary TEXT NOT NULL,
    preventive_recommendation TEXT NOT NULL,
    is_actioned BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hostel_id) REFERENCES hostels(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 28. AUDIT LOGS TABLE
DROP TABLE IF EXISTS audit_logs;
CREATE TABLE audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    action VARCHAR(100) NOT NULL,
    module VARCHAR(50) NOT NULL,
    record_id VARCHAR(50) NULL,
    previous_value TEXT NULL,
    new_value TEXT NULL,
    ip_address VARCHAR(50) NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 29. AI INTERACTION LOGS TABLE
DROP TABLE IF EXISTS ai_interaction_logs;
CREATE TABLE ai_interaction_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    service_name VARCHAR(50) NOT NULL,
    prompt_preview TEXT NULL,
    model_used VARCHAR(50) DEFAULT 'gemini-1.5-flash',
    is_fallback BOOLEAN DEFAULT FALSE,
    response_preview TEXT NULL,
    latency_ms INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 30. SYSTEM SETTINGS TABLE (Founder / Super Admin Global Control)
DROP TABLE IF EXISTS system_settings;
CREATE TABLE system_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    setting_key VARCHAR(60) NOT NULL UNIQUE,
    setting_value TEXT NOT NULL,
    category VARCHAR(40) DEFAULT 'general',
    description VARCHAR(255) NULL,
    updated_by_user_id INT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (updated_by_user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_sys_setting_key (setting_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 31. AI MODULE SETTINGS TABLE (Founder AI Control Center)
DROP TABLE IF EXISTS ai_module_settings;
CREATE TABLE ai_module_settings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    module_code VARCHAR(50) NOT NULL UNIQUE,
    display_name VARCHAR(100) NOT NULL,
    description VARCHAR(255) NOT NULL,
    is_enabled BOOLEAN DEFAULT TRUE,
    model_override VARCHAR(50) DEFAULT 'gemini-3.8-flash',
    total_invocations INT DEFAULT 0,
    total_fallbacks INT DEFAULT 0,
    last_invoked_at DATETIME NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_ai_module_code (module_code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ==============================================================================
-- INITIAL CORE DATA SEEDING
-- ==============================================================================

-- Exactly the 4 specified Hostels
INSERT INTO hostels (id, name, code, description, capacity, warden_name, contact_number) VALUES
(1, 'Krishna', 'KRI', 'Krishna Senior Boys Hostel & Blocks A-C', 250, 'Dr. Ramesh Rao', '+91 98450 11001'),
(2, 'Tunga', 'TUN', 'Tunga Junior Boys Hostel & Blocks D-F', 200, 'Dr. Ramesh Rao', '+91 98450 11001'),
(3, 'Bhadra', 'BHA', 'Bhadra Engineering Boys Hostel & Blocks G-H', 220, 'Dr. Ramesh Rao', '+91 98450 11001'),
(4, 'Sharavathi', 'SHA', 'Sharavathi Technology Boys Hostel & Blocks A-E', 300, 'Dr. Ramesh Rao', '+91 98450 11001')
ON DUPLICATE KEY UPDATE name=VALUES(name);

-- Academic Branches
INSERT INTO branches (id, code, name) VALUES
(1, 'CSE', 'Computer Science and Engineering (CSE)'),
(2, 'ISE', 'Information Science and Engineering (ISE)'),
(3, 'ECE', 'Electronics and Communication Engineering (ECE)'),
(4, 'EEE', 'Electrical and Electronics Engineering (EEE)'),
(5, 'ME', 'Mechanical Engineering (ME)'),
(6, 'CV', 'Civil Engineering (CV)'),
(7, 'AIML', 'Artificial Intelligence and Machine Learning (AIML)'),
(8, 'AI&DS', 'Artificial Intelligence and Data Science (AI&DS)'),
(9, 'Other', 'Other Academic Department')
ON DUPLICATE KEY UPDATE name=VALUES(name);

SET FOREIGN_KEY_CHECKS = 1;
