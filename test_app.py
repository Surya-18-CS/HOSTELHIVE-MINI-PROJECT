import unittest
from datetime import datetime
from app import create_app
from app.extensions import db
from app.models import User, StudentProfile, Complaint, StudentMovement, MessMenu, MessMenuItem, LostFoundItem, ParentContact

class HostelHiveTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        self.ctx.pop()

    def test_landing_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'HOSTELHIVE', response.data)
        self.assertIn(b'Smarter Living.', response.data)
        self.assertIn(b'Krishna', response.data)
        self.assertIn(b'Sharavathi', response.data)

    def test_login_routes_accessible(self):
        r1 = self.client.get('/student/login')
        self.assertEqual(r1.status_code, 200)
        self.assertIn(b'Resident Sign In', r1.data)

        r2 = self.client.get('/warden/login')
        self.assertEqual(r2.status_code, 200)
        self.assertIn(b'Warden Authentication', r2.data)

        r3 = self.client.get('/employee/login')
        self.assertEqual(r3.status_code, 200)
        self.assertIn(b'Employee Sign In', r3.data)

        r4 = self.client.get('/parent/login')
        self.assertEqual(r4.status_code, 200)
        self.assertIn(b'Parent Sign In', r4.data)

    def test_student_registration_page(self):
        # 1. Clean GET request
        response = self.client.get('/student/register')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Hostel Resident Registration', response.data)
        self.assertIn(b'Optional', response.data)
        self.assertIn(b'Evaluation Shortcut: 1-Click Demo Applicant Fill', response.data)

        # 2. While authenticated as warden, visiting registration must not redirect-trap
        self.client.post('/warden/login', data={'email': 'warden@hostelhive.edu', 'password': 'Warden@123'}, follow_redirects=True)
        r_auth = self.client.get('/student/register')
        self.assertEqual(r_auth.status_code, 200)
        self.assertIn(b'Currently logged in as', r_auth.data)
        self.assertIn(b'warden@hostelhive.edu', r_auth.data)
        self.client.get('/logout')

    def test_student_registration_submission_and_approval_queue(self):
        # 1. Test validation error (short phone, mismatch password)
        err_resp = self.client.post('/student/register', data={
            'full_name': 'Incomplete Applicant',
            'phone_number': '123',
            'email': 'incomplete@student.hostelhive.edu',
            'room_number': 'C-101',
            'branch_id': 1,
            'hostel_id': 1,
            'year_of_study': 1,
            'parent_name': 'Parent Name',
            'parent_phone': '9845011111',
            'password': 'Password123',
            'confirm_password': 'MismatchPassword'
        })
        self.assertEqual(err_resp.status_code, 200)
        self.assertIn(b'Valid 10-digit mobile number required', err_resp.data)
        self.assertIn(b'Passwords do not match', err_resp.data)
        # Verify entered values are preserved in form_data
        self.assertIn(b'Incomplete Applicant', err_resp.data)

        # 2. Test successful registration with OPTIONAL USN (empty USN)
        import random
        rand_id = random.randint(1000, 9999)
        test_email = f'new_applicant_{rand_id}@student.hostelhive.edu'
        reg_resp = self.client.post('/student/register', data={
            'full_name': 'Kiran Applicant',
            'phone_number': '9845077123',
            'email': test_email,
            'room_number': 'C-104',
            'branch_id': 1,
            'hostel_id': 1,
            'year_of_study': 1,
            'usn': '', # Empty optional USN
            'parent_name': 'Anand Applicant',
            'parent_phone': '9845088234',
            'password': 'Student@123',
            'confirm_password': 'Student@123'
        }, follow_redirects=True)
        self.assertEqual(reg_resp.status_code, 200)
        self.assertIn(b'Registration submitted successfully', reg_resp.data)

        # 3. Verify database records
        new_user = User.query.filter_by(email=test_email).first()
        self.assertIsNotNone(new_user)
        self.assertEqual(new_user.role, 'student')
        self.assertIsNotNone(new_user.student_profile)
        self.assertEqual(new_user.student_profile.approval_status, 'pending')
        self.assertIsNone(new_user.student_profile.usn) # USN is properly None
        self.assertTrue(new_user.student_profile.student_id.startswith('STU-2026-'))
        
        # Verify Parent Contact
        parent_contact = ParentContact.query.filter_by(student_id=new_user.student_profile.id).first()
        self.assertIsNotNone(parent_contact)
        self.assertEqual(parent_contact.parent_name, 'Anand Applicant')
        self.assertEqual(parent_contact.parent_phone, '9845088234')

        # 4. Login as Warden and verify student appears in pending approvals queue
        self.client.post('/warden/login', data={'email': 'warden@hostelhive.edu', 'password': 'Warden@123'}, follow_redirects=True)
        queue_resp = self.client.get('/warden/approvals')
        self.assertEqual(queue_resp.status_code, 200)
        self.assertIn(b'Kiran Applicant', queue_resp.data)
        self.assertIn(new_user.student_profile.student_id.encode(), queue_resp.data)
        self.client.get('/logout')

    def test_warden_login_and_dashboard(self):
        # Authenticate with seeded warden
        login_resp = self.client.post('/warden/login', data={
            'email': 'warden@hostelhive.edu',
            'password': 'Warden@123'
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b'Executive Operations Overview', login_resp.data)
        self.assertIn(b'Krishna Hostel', login_resp.data)

    def test_student_login_by_id_and_dashboard(self):
        # Authenticate with seeded student ID
        login_resp = self.client.post('/student/login', data={
            'identifier': 'STU-2026-1001',
            'password': 'Student@123'
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b'Rahul Sharma', login_resp.data)
        self.assertIn(b'GOING OUT', login_resp.data)

    def test_employee_login_and_tasks(self):
        # Authenticate with seeded employee ID
        login_resp = self.client.post('/employee/login', data={
            'identifier': 'EMP-2026-0101',
            'password': 'Staff@123'
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b'Gopal Sharma', login_resp.data)
        self.assertIn(b'Electrician', login_resp.data)

    def test_metrics_api_endpoint(self):
        # Login first
        self.client.post('/warden/login', data={'email': 'warden@hostelhive.edu', 'password': 'Warden@123'})
        resp = self.client.get('/reports/api/metrics')
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('categories', data)
        self.assertIn('priorities', data)
        self.assertIn('occupancy', data)

    def test_hivemate_query_api(self):
        self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'})
        resp = self.client.post('/hivemate/ask', json={'query': 'What is today\'s dinner?'})
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertIn('answer', data)
        self.assertTrue(len(data['answer']) > 0)

    def test_student_outing_and_return_workflow(self):
        from datetime import timedelta
        # Ensure student is inside first and close any stale movements
        stu = StudentProfile.query.filter_by(student_id='STU-2026-1001').first()
        if stu:
            stu.current_movement_status = 'INSIDE'
            from app.models import StudentMovement
            for m in StudentMovement.query.filter_by(student_id=stu.id, is_active=True).all():
                m.is_active = False
                m.actual_entry_at = datetime.utcnow()
            db.session.commit()

        # Login as Rahul (currently INSIDE)
        self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'})
        
        future_date = (datetime.now() + timedelta(days=2)).strftime('%Y-%m-%d')
        # 1. Clock Out
        resp_out = self.client.post('/student/movement/going-out', data={
            'destination': 'Central City Library',
            'reason': 'Studying operating systems',
            'expected_return_date': future_date,
            'expected_return_time': '20:00'
        }, follow_redirects=True)
        self.assertEqual(resp_out.status_code, 200)
        self.assertIn(b'STATUS: CURRENTLY OUTSIDE', resp_out.data)
        
        # 2. Clock Back In
        resp_in = self.client.post('/student/movement/im-back', follow_redirects=True)
        self.assertEqual(resp_in.status_code, 200)
        self.assertIn(b'STATUS: INSIDE HOSTEL', resp_in.data)

    def test_student_custom_date_time_outing_and_return(self):
        from datetime import timedelta
        stu = StudentProfile.query.filter_by(student_id='STU-2026-1001').first()
        if stu:
            stu.current_movement_status = 'INSIDE'
            for m in StudentMovement.query.filter_by(student_id=stu.id, is_active=True).all():
                m.is_active = False
            db.session.commit()

        self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'})

        dep_dt = datetime.now() + timedelta(days=1)
        ret_expected_dt = dep_dt + timedelta(hours=3)
        ret_actual_dt = dep_dt + timedelta(hours=2)

        resp_out = self.client.post('/student/movement/going-out', data={
            'destination': 'Campus Tech Fest',
            'reason': 'Hackathon seminar',
            'departure_date': dep_dt.strftime('%Y-%m-%d'),
            'departure_time': dep_dt.strftime('%H:%M'),
            'expected_return_date': ret_expected_dt.strftime('%Y-%m-%d'),
            'expected_return_time': ret_expected_dt.strftime('%H:%M'),
            'next': 'movements',
        }, follow_redirects=True)
        self.assertEqual(resp_out.status_code, 200)
        self.assertIn(b'Hostel In/Out Movement Register', resp_out.data)

        mv = StudentMovement.query.filter_by(student_id=stu.id, is_active=True).order_by(StudentMovement.id.desc()).first()
        self.assertIsNotNone(mv)
        self.assertEqual(mv.actual_exit_at.strftime('%Y-%m-%d %H:%M'), dep_dt.strftime('%Y-%m-%d %H:%M'))

        # Reject custom return timestamp earlier than departure timestamp
        bad_ret = dep_dt - timedelta(hours=1)
        resp_bad = self.client.post('/student/movement/im-back', data={
            'return_date': bad_ret.strftime('%Y-%m-%d'),
            'return_time': bad_ret.strftime('%H:%M'),
            'next': 'movements',
        }, follow_redirects=True)
        self.assertEqual(resp_bad.status_code, 200)
        self.assertIn(b'cannot be earlier than your departure time', resp_bad.data)

        # Accept valid custom return date & time
        resp_in = self.client.post('/student/movement/im-back', data={
            'return_date': ret_actual_dt.strftime('%Y-%m-%d'),
            'return_time': ret_actual_dt.strftime('%H:%M'),
            'next': 'movements',
        }, follow_redirects=True)
        self.assertEqual(resp_in.status_code, 200)
        mv_done = db.session.get(StudentMovement, mv.id)
        self.assertFalse(mv_done.is_active)
        self.assertEqual(mv_done.actual_return_at.strftime('%Y-%m-%d %H:%M'), ret_actual_dt.strftime('%Y-%m-%d %H:%M'))

    def test_complaint_submission_workflow(self):
        self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'})
        resp = self.client.post('/complaints/student/submit', data={
            'title': 'Corridor tube light flickering constantly',
            'category': 'Electricity',
            'room_number': 'A-204',
            'description': 'Light bulb capacitor makes buzzing sound and blinks'
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'submitted successfully', resp.data)

    def test_food_feedback_submission(self):
        self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'})
        resp = self.client.post('/mess/student/feedback', data={
            'meal_type': 'Lunch',
            'meal_date': '2026-11-23',
            'rating': '5',
            'category': 'taste',
            'comments': 'Crispy papad and delicious dal!'
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'feedback', resp.data.lower())

    def test_founder_login_and_access(self):
        # 1. Access login portal
        resp = self.client.get('/owner-console/login')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Founder Command Center', resp.data)

        # 2. Authenticate
        login_resp = self.client.post('/owner-console/login', data={
            'email': 'founder@hostelhive.internal',
            'password': 'Founder@2026!'
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b'Executive Command Center', login_resp.data)
        self.assertIn(b'Krishna Hostel', login_resp.data)

        # 3. Access AI Control Center
        ai_resp = self.client.get('/owner-console/ai-control')
        self.assertEqual(ai_resp.status_code, 200)
        self.assertIn(b'AI Control Center', ai_resp.data)

        # 4. Access User Management
        users_resp = self.client.get('/owner-console/users')
        self.assertEqual(users_resp.status_code, 200)
        self.assertIn(b'Global Identity', users_resp.data)

    def test_unauthorized_access_denied_for_founder_routes(self):
        # Student cannot access founder console
        self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'})
        resp = self.client.get('/owner-console/dashboard', follow_redirects=True)
        # Should be redirected away with access denied
        self.assertNotIn(b'Executive Command Center', resp.data)

    def test_student_registration_with_parent_contact(self):
        timestamp = int(datetime.utcnow().timestamp())
        reg_resp = self.client.post('/student/register', data={
            'full_name': f'New Student {timestamp}',
            'phone_number': '9876543210',
            'email': f'student_{timestamp}@hostelhive.edu',
            'room_number': 'B-301',
            'branch_id': '1',
            'hostel_id': '1',
            'year_of_study': '1',
            'usn': '', # Empty optional USN
            'parent_name': 'Ramesh Senior',
            'parent_phone': '9845012345',
            'password': 'Password@123',
            'confirm_password': 'Password@123'
        }, follow_redirects=True)
        self.assertEqual(reg_resp.status_code, 200)
        self.assertIn(b'Registration submitted successfully', reg_resp.data)

    def test_ai_fake_complaint_detection_flagging(self):
        self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'})
        # Submit a gibberish complaint to trigger suspicious detection
        resp = self.client.post('/complaints/student/submit', data={
            'title': 'asdfghjkl zzzzzzz',
            'category': 'Electricity',
            'room_number': 'A-204',
            'description': 'asdasdasd qwerqwer 111111111'
        }, follow_redirects=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'routine warden verification', resp.data)

    def test_warden_verification_queue_and_approval(self):
        # 1. Login as warden
        self.client.post('/warden/login', data={'email': 'warden@hostelhive.edu', 'password': 'Warden@123'})
        
        # 2. Access verification queue
        queue_resp = self.client.get('/complaints/warden/verification-queue')
        self.assertEqual(queue_resp.status_code, 200)
        self.assertIn(b'Verification Queue', queue_resp.data)

        # 3. Find a pending complaint to act upon
        pending = Complaint.query.filter(Complaint.verification_status.in_(['Pending Verification', 'Needs Info', 'Physical Inspection'])).first()
        if not pending:
            pending = Complaint.query.first()
            if pending:
                pending.verification_status = 'Pending Verification'
                db.session.commit()

        if pending:
            act_resp = self.client.post(f'/complaints/warden/{pending.id}/verification-action', data={
                'action': 'approve',
                'remarks': 'Inspected and verified genuine.'
            }, follow_redirects=True)
            self.assertEqual(act_resp.status_code, 200)
            self.assertIn(b'verified and approved', act_resp.data.lower())

    def test_employee_task_update_workflow(self):
        # 1. Login as employee
        self.client.post('/employee/login', data={'identifier': 'EMP-2026-0101', 'password': 'Staff@123'})
        emp = User.query.filter_by(email='electrician.krishna@hostelhive.edu').first().employee_profile
        
        # 2. Get task or assign one
        from app.models import Task
        task = Task.query.filter_by(employee_id=emp.id).first()
        if not task:
            task = Task(
                task_code='TSK-TEST-001',
                title='Test Repair Order',
                description='Repair light socket',
                employee_id=emp.id,
                hostel_id=1,
                priority='Medium Priority',
                status='Assigned'
            )
            db.session.add(task)
            db.session.commit()

        # 3. Update task to In Progress
        upd_resp = self.client.post(f'/employee/task/{task.id}/update', data={
            'status': 'In Progress',
            'remarks': 'Diagnosing wiring continuity'
        }, follow_redirects=True)
        self.assertEqual(upd_resp.status_code, 200)
        self.assertIn(b'In Progress', upd_resp.data)

    def test_founder_ai_control_toggle_and_settings(self):
        # 1. Authenticate as Founder
        self.client.post('/owner-console/login', data={'email': 'founder@hostelhive.internal', 'password': 'Founder@2026!'})
        
        # 2. Toggle module
        from app.models import AiModuleSetting
        module = AiModuleSetting.query.first()
        if module:
            toggle_resp = self.client.post(f'/owner-console/ai-control/{module.id}/toggle', follow_redirects=True)
            self.assertEqual(toggle_resp.status_code, 200)

        # 3. Access & update system settings
        settings_resp = self.client.get('/owner-console/settings')
        self.assertEqual(settings_resp.status_code, 200)
        self.assertIn(b'Global System Settings', settings_resp.data)

    def test_lost_and_found_reporting_workflow(self):
        # 1. Login as student
        self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'})
        
        # 2. Submit lost item report
        rep_resp = self.client.post('/lost-found/report', data={
            'report_type': 'lost',
            'item_name': 'Black Leather Wallet with ID',
            'category': 'Wallets',
            'location': 'Near Krishna Mess Counter',
            'event_date': '2026-11-24',
            'color': 'Black',
            'brand': 'Wildcraft',
            'distinguishing_marks': 'College RFID card inside front slot',
            'description': 'Lost my wallet during breakfast rush.'
        }, follow_redirects=True)
        self.assertEqual(rep_resp.status_code, 200)
        self.assertIn(b'reported successfully', rep_resp.data.lower())

    def test_multi_role_session_switching_without_trapping(self):
        # 1. Login as Student
        r1 = self.client.post('/student/login', data={'identifier': 'STU-2026-1001', 'password': 'Student@123'}, follow_redirects=True)
        self.assertEqual(r1.status_code, 200)
        self.assertIn(b'Rahul Sharma', r1.data)

        # 2. Directly visit warden login page without explicit logout (must render login and show active banner)
        r2_get = self.client.get('/warden/login')
        self.assertEqual(r2_get.status_code, 200)
        self.assertIn(b'Warden Authentication', r2_get.data)
        self.assertIn(b'Active Session', r2_get.data)

        # 3. Authenticate as Warden (session must switch cleanly)
        r2_post = self.client.post('/warden/login', data={'email': 'warden@hostelhive.edu', 'password': 'Warden@123'}, follow_redirects=True)
        self.assertEqual(r2_post.status_code, 200)
        self.assertIn(b'Executive Operations Overview', r2_post.data)

        # 4. Directly visit employee login page and authenticate as Employee
        r3_post = self.client.post('/employee/login', data={'identifier': 'EMP-2026-0101', 'password': 'Staff@123'}, follow_redirects=True)
        self.assertEqual(r3_post.status_code, 200)
        self.assertIn(b'Gopal Sharma', r3_post.data)

        # 5. Switch to Founder Console login and authenticate
        r4_post = self.client.post('/owner-console/login', data={'email': 'founder@hostelhive.internal', 'password': 'Founder@2026!'}, follow_redirects=True)
        self.assertEqual(r4_post.status_code, 200)
        self.assertIn(b'Founder Command Center', r4_post.data)

        # 6. Universal Logout -> redirects cleanly to landing page
        r_logout = self.client.get('/logout', follow_redirects=True)
        self.assertEqual(r_logout.status_code, 200)
        self.assertIn(b'logged out successfully', r_logout.data.lower())
        self.assertIn(b'Portal Login', r_logout.data)

    def test_warden_occupancy_and_movements_page(self):
        # Authenticate as Warden
        self.client.post('/warden/login', data={'email': 'warden@hostelhive.edu', 'password': 'Warden@123'}, follow_redirects=True)
        # Fetch movements page (Occupancy & Outings)
        resp = self.client.get('/warden/movements')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Gate In/Out Movement Monitoring', resp.data)
        self.assertIn(b'Overdue Returns', resp.data)

    def test_parent_portal_features_and_security(self):
        # 1. Clean GET on /parent/login
        get_resp = self.client.get('/parent/login')
        self.assertEqual(get_resp.status_code, 200)
        self.assertIn(b'Parent Sign In', get_resp.data)
        self.assertIn(b'Registered Parent Mobile Number', get_resp.data)

        # 2. Invalid parent login attempt (unregistered phone/name)
        bad_login = self.client.post('/parent/login', data={
            'parent_phone': '0000000000',
            'parent_name': 'Unknown Person'
        }, follow_redirects=True)
        self.assertEqual(bad_login.status_code, 200)
        self.assertIn(b'No parent account found matching the provided Name and Phone Number', bad_login.data)

        # 3. Successful parent login using registered parent details
        # Using Manoj Sharma (parent of Rahul Sharma STU-2026-1001, phone: +91 98450 44001)
        login_resp = self.client.post('/parent/login', data={
            'parent_phone': '9845044001',
            'parent_name': 'Manoj Sharma'
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b'Welcome, Manoj Sharma', login_resp.data)
        self.assertIn(b'Rahul Sharma', login_resp.data)

        # 4. Verify Access to Section 1: Announcements
        ann_resp = self.client.get('/parent/announcements')
        self.assertEqual(ann_resp.status_code, 200)
        self.assertIn(b'Campus &amp; Hostel Circulars', ann_resp.data)

        # 5. Verify Access to Section 2: In and Out Section (Movements)
        mov_resp = self.client.get('/parent/movements')
        self.assertEqual(mov_resp.status_code, 200)
        self.assertIn(b'Gate In &amp; Out Register', mov_resp.data)

        # 6. Verify Access to Section 3: Food Menu (Mess)
        mess_resp = self.client.get('/parent/mess')
        self.assertEqual(mess_resp.status_code, 200)
        self.assertIn(b'Campus Dining &amp; Food Menu', mess_resp.data)
        self.assertIn(b'Breakfast', mess_resp.data)
        self.assertIn(b'Lunch', mess_resp.data)
        # Check day selector tabs
        self.assertIn(b'Monday', mess_resp.data)
        self.assertIn(b'Wednesday', mess_resp.data)
        # Check that menu items are rendered
        mon_resp = self.client.get('/parent/mess?day=Monday')
        self.assertEqual(mon_resp.status_code, 200)
        self.assertIn(b'Idli', mon_resp.data)
        self.assertIn(b'Medu Vada', mon_resp.data)

        # 7. Verify Access to Section 4: Complaints by his son only
        cmp_resp = self.client.get('/parent/complaints')
        self.assertEqual(cmp_resp.status_code, 200)
        self.assertIn(b'Maintenance &amp; Facility Issues', cmp_resp.data)
        self.assertIn(b'Strictly Isolated to Ward Records', cmp_resp.data)

        # 8. Security Isolation Test: Parent must NOT access student dashboard or warden dashboard
        unauth_student = self.client.get('/student/dashboard', follow_redirects=True)
        # Should redirect back to parent dashboard with access denied warning
        self.assertIn(b'Access denied', unauth_student.data)
        self.assertIn(b'Parent Safety Overview', unauth_student.data)

        unauth_warden = self.client.get('/warden/dashboard', follow_redirects=True)
        self.assertIn(b'Access denied', unauth_warden.data)
        self.assertIn(b'Parent Safety Overview', unauth_warden.data)

        # 9. Clean Parent Logout
        logout_resp = self.client.get('/logout', follow_redirects=True)
        self.assertEqual(logout_resp.status_code, 200)
        self.assertIn(b'Portal Login', logout_resp.data)

    def test_forgot_password_telegram_in_out_bot_delivery(self):
        import os
        import re
        from unittest.mock import patch, MagicMock

        # 1. GET /forgot-password renders Telegram recovery form
        get_resp = self.client.get('/forgot-password')
        self.assertEqual(get_resp.status_code, 200)
        self.assertIn(b'Send Reset Link to Telegram', get_resp.data)

        # 2. Mock Telegram Bot API for In/Out bot delivery
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {'ok': True, 'result': {'message_id': 9001}}

        with patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_bot_token', 'TELEGRAM_CHAT_ID': '123456789'}):
            with patch('requests.post', return_value=mock_resp) as mock_post:
                post_resp = self.client.post('/forgot-password', data={'identifier': 'STU-2026-1001'})
                self.assertEqual(post_resp.status_code, 200)
                self.assertIn(b'Reset Link Sent to Telegram', post_resp.data)
                self.assertIn(b'***6789', post_resp.data)
                # Ensure reset URL is NOT exposed publicly on the webpage
                self.assertNotIn(b'/reset-password/', post_resp.data)

                self.assertTrue(mock_post.called)
                call_args = mock_post.call_args
                self.assertIn('api.telegram.org/bottest_bot_token/sendMessage', call_args[0][0])
                sent_text = call_args[1]['json']['text']
                self.assertIn('HOSTELHIVE PASSWORD RESET', sent_text)
                self.assertTrue(sent_text.strip().endswith('Reset Password Now</a>'))
                self.assertNotIn('safely ignore this message', sent_text)
                match = re.search(r'(https?://[^\s"<]+/reset-password/[^\s"<]+)', sent_text)
                self.assertIsNotNone(match, 'Reset link URL should be present in Telegram message')
                reset_path = '/' + match.group(1).split('/', 3)[3]

        # 3. Complete password reset using the token delivered to Telegram, then restore original password
        student_user = StudentProfile.query.filter_by(student_id='STU-2026-1001').first().user
        try:
            reset_get = self.client.get(reset_path)
            self.assertEqual(reset_get.status_code, 200)
            self.assertIn(b'Set New Password', reset_get.data)

            reset_post = self.client.post(reset_path, data={
                'new_password': 'TempReset@2026',
                'confirm_password': 'TempReset@2026'
            }, follow_redirects=True)
            self.assertEqual(reset_post.status_code, 200)
            self.assertIn(b'successfully updated', reset_post.data.lower())

            # Verify login with new password succeeds
            login_resp = self.client.post('/student/login', data={
                'identifier': 'STU-2026-1001',
                'password': 'TempReset@2026'
            }, follow_redirects=True)
            self.assertEqual(login_resp.status_code, 200)
            self.assertIn(b'Rahul Sharma', login_resp.data)

            # 4. Logged-in /change-password also dispatches via Telegram In/Out bot
            with patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_bot_token', 'TELEGRAM_CHAT_ID': '123456789'}):
                with patch('requests.post', return_value=mock_resp) as mock_chg_post:
                    chg_resp = self.client.post('/change-password', follow_redirects=True)
                    self.assertEqual(chg_resp.status_code, 200)
                    self.assertTrue(mock_chg_post.called)
                    self.assertIn(b'Password reset link sent to HostelHive In/Out Telegram Bot', chg_resp.data)
        finally:
            student_user.set_password('Student@123')
            db.session.commit()

    def test_csrf_and_upload_security(self):
        import io
        import re as _re
        csrf_app = create_app()
        csrf_app.config['TESTING'] = True
        csrf_app.config['WTF_CSRF_ENABLED'] = True
        c = csrf_app.test_client()

        # 1. POST without CSRF token must fail with 400
        no_csrf_resp = c.post('/student/login', data={
            'identifier': 'STU-2026-1001',
            'password': 'Student@123'
        })
        self.assertEqual(no_csrf_resp.status_code, 400)

        # 2. Extract CSRF token from GET page and login cleanly
        get_login = c.get('/student/login')
        m = _re.search(r'<meta name="csrf-token" content="([^"]+)"', get_login.get_data(as_text=True))
        self.assertIsNotNone(m)
        token = m.group(1)

        ok_resp = c.post('/student/login', data={
            'identifier': 'STU-2026-1001',
            'password': 'Student@123',
            'csrf_token': token
        }, follow_redirects=True)
        self.assertEqual(ok_resp.status_code, 200)
        self.assertIn(b'Rahul Sharma', ok_resp.data)

        # 3. Disallowed upload extension (.html) is rejected cleanly
        get_cmp = c.get('/complaints/student/submit')
        m2 = _re.search(r'<meta name="csrf-token" content="([^"]+)"', get_cmp.get_data(as_text=True))
        bad_upload = c.post('/complaints/student/submit', data={
            'title': 'Corridor ceiling fan rattling',
            'category': 'Electricity',
            'room_number': 'A-204',
            'description': 'Ceiling fan vibrates loudly when running on high speed',
            'photo': (io.BytesIO(b'<script>alert(1)</script>'), 'evil.html'),
            'csrf_token': m2.group(1)
        }, content_type='multipart/form-data', follow_redirects=True)
        self.assertEqual(bad_upload.status_code, 200)
        self.assertIn(b'Unsupported file type', bad_upload.data)

        # 4. Unauthenticated access to /uploads/<filename> is blocked (redirects to login)
        anon_client = csrf_app.test_client()
        up_resp = anon_client.get('/uploads/nonexistent.png')
        self.assertEqual(up_resp.status_code, 302)

    def test_auth_rbac_open_redirect_and_single_use_reset(self):
        # 1. Open redirect on login ?next=https://evil.example must fall back to dashboard
        r_redir = self.client.post('/student/login?next=https://evil.example/phish', data={
            'identifier': 'STU-2026-1001',
            'password': 'Student@123'
        }, follow_redirects=False)
        self.assertEqual(r_redir.status_code, 302)
        self.assertIn('/student/dashboard', r_redir.headers.get('Location', ''))
        self.assertNotIn('evil.example', r_redir.headers.get('Location', ''))

        # 2. Student cannot access warden-only /reports/api/metrics
        r_metrics = self.client.get('/reports/api/metrics', follow_redirects=True)
        self.assertIn(b'Access denied', r_metrics.data)

        # 3. Parent login rejects partial 3-char word fragment
        self.client.get('/logout')
        bad_parent = self.client.post('/parent/login', data={
            'parent_phone': '9845044001',
            'parent_name': 'Man'
        }, follow_redirects=True)
        self.assertIn(b'No parent account found', bad_parent.data)

        # 4. Password reset token cannot be replayed after password change
        from app.auth.routes import _create_single_use_reset_token
        stu = StudentProfile.query.filter_by(student_id='STU-2026-1001').first().user
        token = _create_single_use_reset_token(stu)
        try:
            r1 = self.client.post(f'/reset-password/{token}', data={
                'new_password': 'NewStrongPass@1',
                'confirm_password': 'NewStrongPass@1'
            }, follow_redirects=True)
            self.assertEqual(r1.status_code, 200)
            self.assertIn(b'successfully updated', r1.data.lower())

            # Replay same token
            r2 = self.client.get(f'/reset-password/{token}', follow_redirects=True)
            self.assertIn(b'already been used', r2.data.lower())
        finally:
            stu.set_password('Student@123')
            db.session.commit()

    def test_security_headers_and_csv_sanitization(self):
        from app.services.security_service import sanitize_csv_cell
        self.assertEqual(sanitize_csv_cell('=cmd|calc'), "'=cmd|calc")
        self.assertEqual(sanitize_csv_cell('+SUM(A1)'), "'+SUM(A1)")
        self.assertEqual(sanitize_csv_cell('Normal Room'), 'Normal Room')

        resp = self.client.get('/')
        self.assertEqual(resp.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertEqual(resp.headers.get('X-Frame-Options'), 'SAMEORIGIN')
        self.assertIn("frame-ancestors 'self'", resp.headers.get('Content-Security-Policy', ''))
        self.assertIn("object-src 'none'", resp.headers.get('Content-Security-Policy', ''))
        self.assertIn("manifest-src 'self'", resp.headers.get('Content-Security-Policy', ''))
        self.assertIn("worker-src 'self'", resp.headers.get('Content-Security-Policy', ''))

        # PWA endpoints & mobile assets
        man_resp = self.client.get('/manifest.webmanifest')
        self.assertEqual(man_resp.status_code, 200)
        self.assertIn(b'"display": "standalone"', man_resp.data)
        sw_resp = self.client.get('/sw.js')
        self.assertEqual(sw_resp.status_code, 200)
        self.assertEqual(sw_resp.headers.get('Service-Worker-Allowed'), '/')
        self.assertIn(b'/static/', sw_resp.data)
        mob_css = self.client.get('/static/css/mobile.css')
        self.assertEqual(mob_css.status_code, 200)
        self.assertIn(b'hh-mobile-options-ribbon', mob_css.data)
        dash_js = self.client.get('/static/js/dashboard.js')
        self.assertEqual(dash_js.status_code, 200)
        self.assertIn(b'hhMobileOptionsRibbon', dash_js.data)
        self.assertIn(b'hh-landing-mobile-strip', resp.data)
        icon_resp = self.client.get('/static/img/icon-192.png')
        self.assertEqual(icon_resp.status_code, 200)

    def test_parent_first_login_mandatory_telegram_activation_gate(self):
        import os
        from unittest.mock import patch, MagicMock
        from app.services.sms_service import TelegramService

        ts = int(datetime.utcnow().timestamp())
        email = f'tg.gate.{ts}@hostelhive.edu'
        parent_phone = f'98459{str(ts)[-5:]}'
        parent_name = f'Parent Gate {ts}'

        # 1. Student creates a new account -> ParentContact starts without telegram_chat_id
        reg_resp = self.client.post('/student/register', data={
            'full_name': 'Gate Test Student',
            'phone_number': '9845099887',
            'email': email,
            'room_number': 'B-109',
            'hostel_id': '1',
            'branch_id': '1',
            'year_of_study': '1',
            'parent_name': parent_name,
            'parent_phone': parent_phone,
            'password': 'Student@123',
            'confirm_password': 'Student@123'
        }, follow_redirects=True)
        self.assertEqual(reg_resp.status_code, 200)

        stu_user = User.query.filter_by(email=email).first()
        self.assertIsNotNone(stu_user)
        stu_profile = stu_user.student_profile
        parent_contact = ParentContact.query.filter_by(student_id=stu_profile.id).first()
        self.assertIsNotNone(parent_contact)
        self.assertTrue(parent_contact.telegram_setup_required)
        self.assertFalse((parent_contact.telegram_chat_id or '').strip())

        # 2. First-time parent login MUST land on /parent/telegram-setup instead of /parent/dashboard
        login_resp = self.client.post('/parent/login', data={
            'parent_phone': parent_phone,
            'parent_name': parent_name
        }, follow_redirects=False)
        self.assertEqual(login_resp.status_code, 302)
        self.assertIn('/parent/telegram-setup', login_resp.headers.get('Location', ''))

        setup_page = self.client.get('/parent/telegram-setup')
        self.assertEqual(setup_page.status_code, 200)
        self.assertIn(b'Activate Telegram Bot before entering the Parent Portal', setup_page.data)
        self.assertIn(f'start=link_{stu_profile.id}'.encode(), setup_page.data)

        # 3. Direct access to ANY internal Parent Portal route is blocked until Telegram is active
        for protected_route in ['/parent/dashboard', '/parent/movements', '/parent/mess', '/parent/complaints', '/parent/announcements']:
            blocked = self.client.get(protected_route, follow_redirects=False)
            self.assertEqual(blocked.status_code, 302, f"{protected_route} should redirect while Telegram inactive")
            self.assertIn('/parent/telegram-setup', blocked.headers.get('Location', ''))

        status_before = self.client.get('/parent/telegram-setup/status').get_json()
        self.assertFalse(status_before['active'])

        # 4. Rejected Chat ID verification (e.g., user has not tapped START in Telegram) keeps portal locked
        with patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_bot_token', 'TELEGRAM_BOT_USERNAME': 'MyHostelHive_bot'}):
            mock_me = MagicMock()
            mock_me.status_code = 200
            mock_me.json.return_value = {'ok': True, 'result': {'username': 'MyHostelHive_bot'}}

            mock_fail_send = MagicMock()
            mock_fail_send.status_code = 400
            mock_fail_send.headers = {'content-type': 'application/json'}
            mock_fail_send.json.return_value = {'ok': False, 'description': 'Bad Request: chat not found'}
            mock_fail_send.text = 'Bad Request: chat not found'

            with patch('requests.get', return_value=mock_me), patch('requests.post', return_value=mock_fail_send):
                fail_post = self.client.post('/parent/telegram-setup', data={'telegram_chat_id': '999888777'}, follow_redirects=True)
                self.assertEqual(fail_post.status_code, 200)
                self.assertIn(b'could not reach Chat ID 999888777', fail_post.data)

            still_blocked = self.client.get('/parent/dashboard', follow_redirects=False)
            self.assertEqual(still_blocked.status_code, 302)
            self.assertIn('/parent/telegram-setup', still_blocked.headers.get('Location', ''))

            # 5. Successful verification unlocks the inside Parent Portal
            mock_ok_send = MagicMock()
            mock_ok_send.status_code = 200
            mock_ok_send.headers = {'content-type': 'application/json'}
            mock_ok_send.json.return_value = {'ok': True, 'result': {'message_id': 777}}

            with patch('requests.get', return_value=mock_me), patch('requests.post', return_value=mock_ok_send):
                ok_post = self.client.post('/parent/telegram-setup', data={'telegram_chat_id': '1771179710'}, follow_redirects=True)
                self.assertEqual(ok_post.status_code, 200)
                self.assertIn(b'Parent Safety Overview', ok_post.data)
                self.assertIn(b'Telegram Movement Alerts: ACTIVE', ok_post.data)

        status_after = self.client.get('/parent/telegram-setup/status').get_json()
        self.assertTrue(status_after['active'])
        db.session.refresh(parent_contact)
        self.assertFalse(parent_contact.telegram_setup_required)
        dash_after = self.client.get('/parent/dashboard')
        self.assertEqual(dash_after.status_code, 200)

        # 6. Subsequent login by the SAME parent must NOT ask for Telegram setup again
        self.client.get('/logout')
        second_login = self.client.post('/parent/login', data={
            'parent_phone': parent_phone,
            'parent_name': parent_name
        }, follow_redirects=False)
        self.assertEqual(second_login.status_code, 302)
        self.assertIn('/parent/dashboard', second_login.headers.get('Location', ''))
        self.assertNotIn('/parent/telegram-setup', second_login.headers.get('Location', ''))

        # Even visiting /parent/telegram-setup after onboarding completes redirects directly to dashboard
        revisit_setup = self.client.get('/parent/telegram-setup', follow_redirects=False)
        self.assertEqual(revisit_setup.status_code, 302)
        self.assertIn('/parent/dashboard', revisit_setup.headers.get('Location', ''))

        # 7. Legacy / pre-existing parent (telegram_setup_required=False) goes straight to dashboard
        parent_contact.telegram_chat_id = None
        parent_contact.telegram_setup_required = False
        db.session.commit()
        self.client.get('/logout')
        legacy_login = self.client.post('/parent/login', data={
            'parent_phone': parent_phone,
            'parent_name': parent_name
        }, follow_redirects=False)
        self.assertEqual(legacy_login.status_code, 302)
        self.assertIn('/parent/dashboard', legacy_login.headers.get('Location', ''))

        # 8. Also verify 1-Tap deep link (/start link_<id>) clears onboarding flag automatically for a new student
        parent_contact.telegram_chat_id = None
        parent_contact.telegram_setup_required = True
        db.session.commit()
        blocked_again = self.client.get('/parent/movements', follow_redirects=False)
        self.assertEqual(blocked_again.status_code, 302)
        self.assertIn('/parent/telegram-setup', blocked_again.headers.get('Location', ''))

        with patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_bot_token'}):
            with patch('requests.post') as mock_tg_post:
                TelegramService.process_telegram_update(self.app, {
                    'message': {
                        'chat': {'id': 555444333},
                        'from': {'first_name': parent_name},
                        'text': f'/start link_{stu_profile.id}'
                    }
                })
                self.assertTrue(mock_tg_post.called)

        db.session.refresh(parent_contact)
        self.assertFalse(parent_contact.telegram_setup_required)
        status_deep = self.client.get('/parent/telegram-setup/status').get_json()
        self.assertTrue(status_deep['active'])
        mov_unlocked = self.client.get('/parent/movements')
        self.assertEqual(mov_unlocked.status_code, 200)
        self.assertIn(b'Gate In &amp; Out Register', mov_unlocked.data)

if __name__ == '__main__':
    unittest.main()
