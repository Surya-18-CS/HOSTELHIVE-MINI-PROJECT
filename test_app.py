import unittest
from datetime import datetime
from app import create_app
from app.extensions import db
from app.models import User, StudentProfile, Complaint, StudentMovement, MessMenu, MessMenuItem, LostFoundItem, ParentContact

class HostelHiveTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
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

if __name__ == '__main__':
    unittest.main()
