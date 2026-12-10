import os
from datetime import datetime, timedelta, date
from app import create_app
from app.extensions import db
from app.models import (
    User, StudentProfile, EmployeeProfile, StaffContact, Hostel, Branch, 
    ParentContact, Complaint, ComplaintStatusHistory, ComplaintDuplicateSuggestion,
    StudentMovement, MovementNotificationLog, LostFoundItem, LostFoundAiAnalysis,
    LostFoundMatch, MessMenu, MessMenuItem, MessFeedback, Task, Announcement,
    MaintenanceInsight, SystemSetting, AiModuleSetting
)

app = create_app()

def seed_database():
    with app.app_context():
        print("[HOSTELHIVE SEEDER] Creating all tables...")
        db.create_all()

        # 1. Hostels
        if Hostel.query.count() == 0:
            print("[HOSTELHIVE SEEDER] Seeding Hostels...")
            h1 = Hostel(id=1, name='Krishna', code='KRI', description='Krishna Senior Boys Hostel & Blocks A-C', capacity=250, warden_name='Dr. Ramesh Rao', contact_number='+91 98450 11001')
            h2 = Hostel(id=2, name='Tunga', code='TUN', description='Tunga Junior Boys Hostel & Blocks D-F', capacity=200, warden_name='Dr. Ramesh Rao', contact_number='+91 98450 11001')
            h3 = Hostel(id=3, name='Bhadra', code='BHA', description='Bhadra Engineering Boys Hostel & Blocks G-H', capacity=220, warden_name='Dr. Ramesh Rao', contact_number='+91 98450 11001')
            h4 = Hostel(id=4, name='Sharavathi', code='SHA', description='Sharavathi Technology Boys Hostel & Blocks A-E', capacity=300, warden_name='Dr. Ramesh Rao', contact_number='+91 98450 11001')
            db.session.add_all([h1, h2, h3, h4])
            db.session.commit()

        # 2. Branches
        if Branch.query.count() == 0:
            print("[HOSTELHIVE SEEDER] Seeding Branches...")
            branches = [
                (1, 'CSE', 'Computer Science and Engineering (CSE)'),
                (2, 'ISE', 'Information Science and Engineering (ISE)'),
                (3, 'ECE', 'Electronics and Communication Engineering (ECE)'),
                (4, 'EEE', 'Electrical and Electronics Engineering (EEE)'),
                (5, 'ME', 'Mechanical Engineering (ME)'),
                (6, 'CV', 'Civil Engineering (CV)'),
                (7, 'AIML', 'Artificial Intelligence and Machine Learning (AIML)'),
                (8, 'AI&DS', 'Artificial Intelligence and Data Science (AI&DS)'),
                (9, 'Other', 'Other Academic Department')
            ]
            for bid, bcode, bname in branches:
                db.session.add(Branch(id=bid, code=bcode, name=bname))
            db.session.commit()

        # 2.5 Founder / Super Admin Account (Private Owner Console)
        print("[HOSTELHIVE SEEDER] Seeding Founder / Super Admin Account...")
        founder_user = User.query.filter_by(email='founder@hostelhive.internal').first()
        if not founder_user:
            founder_user = User(
                email='founder@hostelhive.internal',
                role='founder',
                is_active_account=True
            )
            founder_user.set_password('Founder@2026!')
            db.session.add(founder_user)
            db.session.commit()
            print("  -> Created Founder: founder@hostelhive.internal / Founder@2026!")

        # 3. Warden Accounts
        print("[HOSTELHIVE SEEDER] Seeding Warden Admin Account...")
        warden_user = User.query.filter_by(email='warden@hostelhive.edu').first()
        if not warden_user:
            warden_user = User(
                email='warden@hostelhive.edu',
                role='warden',
                is_active_account=True
            )
            warden_user.set_password('Warden@123')
            db.session.add(warden_user)
            db.session.commit()
            print("  -> Created Warden: warden@hostelhive.edu / Warden@123")

        # 4. Employees (Specialized technicians & staff)
        print("[HOSTELHIVE SEEDER] Seeding Employees...")
        emp_data = [
            {
                'email': 'electrician.krishna@hostelhive.edu',
                'id_code': 'EMP-2026-0101',
                'name': 'Gopal Sharma',
                'phone': '+91 98451 22001',
                'desig': 'Senior Electrician',
                'edu': 'ITI Electrical Engineering',
                'tech': 'A-Grade Wireman License & High-Tension Certified',
                'skills': 'Switchgear, MCB panels, 3-Phase wiring, inverter diagnostics',
                'exp': 6.5,
                'spec': 'Electrician',
                'hostel_id': 1, # Krishna
                'workload': 1,
                'is_login': True
            },
            {
                'email': 'plumber.tunga@hostelhive.edu',
                'id_code': 'EMP-2026-0102',
                'name': 'Mahesh Nayak',
                'phone': '+91 98451 22002',
                'desig': 'Hostel Master Plumber',
                'edu': 'Diploma in Mechanical Maintenance',
                'tech': 'Government Certified Master Plumber',
                'skills': 'Pressure pumps, pipeline welding, drainage desilting, solar heater lines',
                'exp': 5.0,
                'spec': 'Plumber',
                'hostel_id': 2, # Tunga
                'workload': 0,
                'is_login': True
            },
            {
                'email': 'wifi.tech@hostelhive.edu',
                'id_code': 'EMP-2026-0103',
                'name': 'Arun Verma',
                'phone': '+91 98451 22003',
                'desig': 'Network & Wi-Fi Technician',
                'edu': 'Diploma in Computer Science & Networking',
                'tech': 'CCNA Certified & Optical Fiber Splicing',
                'skills': 'MikroTik, Cisco switches, Wi-Fi 6 Access Points, RJ45 crimping',
                'exp': 3.5,
                'spec': 'Wi-Fi / Networking Technician',
                'hostel_id': None, # Roving campus-wide
                'workload': 1,
                'is_login': True
            },
            {
                'email': 'carpenter.krishna@hostelhive.edu',
                'id_code': 'EMP-2026-0104',
                'name': 'Raju Mistry',
                'phone': '+91 98451 22004',
                'desig': 'Facility Carpenter',
                'edu': 'Vocational Carpentry Trade Certificate',
                'tech': 'Commercial Furniture & Woodwork Certified',
                'skills': 'Bed framing, door hinges, mortise locks, study tables',
                'exp': 8.0,
                'spec': 'Carpenter',
                'hostel_id': 1,
                'workload': 0,
                'is_login': True
            },
            # Contact-only staff
            {
                'email': None,
                'id_code': 'EMP-2026-0105',
                'name': 'Kishore Kumar',
                'phone': '+91 98451 22005',
                'desig': 'Head Ward Boy',
                'edu': 'Secondary Education',
                'tech': 'First Aid Certified',
                'skills': 'Resident assistance, attendance log, room inspection',
                'exp': 4.0,
                'spec': 'Housekeeping Staff',
                'hostel_id': 1,
                'workload': 0,
                'is_login': False
            },
            {
                'email': None,
                'id_code': 'EMP-2026-0106',
                'name': 'Somanna Gowda',
                'phone': '+91 98451 22006',
                'desig': 'Room Keeper (Blocks A-B)',
                'edu': 'High School',
                'tech': 'Sanitation Hygiene Certified',
                'skills': 'Floor maintenance, room cleaning, trash management',
                'exp': 3.0,
                'spec': 'Housekeeping Staff',
                'hostel_id': 1,
                'workload': 0,
                'is_login': False
            }
        ]

        created_employees = []
        for d in emp_data:
            existing = EmployeeProfile.query.filter_by(employee_id=d['id_code']).first()
            if not existing:
                u_id = None
                if d['is_login'] and d['email']:
                    u = User(email=d['email'], role='employee', is_active_account=True)
                    u.set_password('Staff@123')
                    db.session.add(u)
                    db.session.flush()
                    u_id = u.id
                    
                emp = EmployeeProfile(
                    user_id=u_id,
                    employee_id=d['id_code'],
                    full_name=d['name'],
                    phone_number=d['phone'],
                    email=d['email'],
                    designation=d['desig'],
                    educational_qualification=d['edu'],
                    technical_qualification=d['tech'],
                    skills=d['skills'],
                    work_experience_years=d['exp'],
                    specialization=d['spec'],
                    assigned_hostel_id=d['hostel_id'],
                    current_workload=d['workload'],
                    is_available=True,
                    is_login_enabled=d['is_login'],
                    is_contact_only=(not d['is_login']),
                    status='active'
                )
                db.session.add(emp)
                db.session.flush()
                created_employees.append(emp)
                
                # Staff contact entry
                sc = StaffContact(
                    employee_profile_id=emp.id,
                    name=d['name'],
                    designation=d['desig'],
                    phone_number=d['phone'],
                    hostel_id=d['hostel_id'] or 1,
                    duty_timing='8:00 AM - 5:00 PM',
                    assigned_block='Main Block' if d['hostel_id'] == 1 else 'All Blocks',
                    is_emergency=(d['spec'] == 'Electrician')
                )
                db.session.add(sc)
        db.session.commit()
        print(f"  -> Seeded {len(created_employees)} employees and staff contact directory.")

        # 5. Students
        print("[HOSTELHIVE SEEDER] Seeding Sample Students across Krishna, Tunga, Bhadra, Sharavathi...")
        students_mock = [
            {
                'email': 'rahul.sharma@hostelhive.edu',
                'stu_id': 'STU-2026-1001',
                'usn': '1CR22CS120', # Has USN
                'name': 'Rahul Sharma',
                'phone': '+91 98450 33001',
                'room': 'A-204',
                'branch_id': 1, # CSE
                'hostel_id': 1, # Krishna
                'year': 3,
                'status': 'approved',
                'mov': 'INSIDE',
                'parent_name': 'Manoj Sharma',
                'parent_phone': '+91 98450 44001',
                'parent_rel': 'Father',
                'parent_verified': True,
                'telegram_chat_id': '888999111'
            },
            {
                'email': 'aditya.patel@hostelhive.edu',
                'stu_id': 'STU-2026-1002',
                'usn': None, # USN OPTIONAL: Fresh 1st year student without USN
                'name': 'Aditya Patel',
                'phone': '+91 98450 33002',
                'room': 'D-108',
                'branch_id': 7, # AIML
                'hostel_id': 2, # Tunga
                'year': 1,
                'status': 'approved',
                'mov': 'OUTSIDE', # Currently outside
                'parent_name': 'Dr. Suresh Patel',
                'parent_phone': '+91 98450 44002',
                'parent_rel': 'Father',
                'parent_verified': True
            },
            {
                'email': 'sneha.kulkarni@hostelhive.edu',
                'stu_id': 'STU-2026-1003',
                'usn': '1CR23IS085',
                'name': 'Sneha Kulkarni',
                'phone': '+91 98450 33003',
                'room': 'B-312',
                'branch_id': 2, # ISE
                'hostel_id': 4, # Sharavathi
                'year': 2,
                'status': 'approved',
                'mov': 'INSIDE',
                'parent_name': 'Anuradha Kulkarni',
                'parent_phone': '+91 98450 44003',
                'parent_rel': 'Mother',
                'parent_verified': True
            },
            {
                'email': 'vikram.singh@hostelhive.edu',
                'stu_id': 'STU-2026-1004',
                'usn': None,
                'name': 'Vikram Singh',
                'phone': '+91 98450 33004',
                'room': 'G-201',
                'branch_id': 5, # ME
                'hostel_id': 3, # Bhadra
                'year': 1,
                'status': 'pending', # Pending registration for warden demo
                'mov': 'INSIDE',
                'parent_name': 'Rajendra Singh',
                'parent_phone': '+91 98450 44004',
                'parent_rel': 'Father',
                'parent_verified': False
            }
        ]

        created_students = []
        for sm in students_mock:
            u = User.query.filter_by(email=sm['email']).first()
            if not u:
                u = User(email=sm['email'], role='student', is_active_account=True)
                u.set_password('Student@123')
                db.session.add(u)
                db.session.flush()

                stu = StudentProfile(
                    user_id=u.id,
                    student_id=sm['stu_id'],
                    usn=sm['usn'],
                    full_name=sm['name'],
                    phone_number=sm['phone'],
                    room_number=sm['room'],
                    branch_id=sm['branch_id'],
                    hostel_id=sm['hostel_id'],
                    year_of_study=sm['year'],
                    approval_status=sm['status'],
                    current_movement_status=sm['mov']
                )
                db.session.add(stu)
                db.session.flush()
                created_students.append(stu)

                # Parent Contact
                if sm.get('parent_name'):
                    pc = ParentContact(
                        student_id=stu.id,
                        parent_name=sm['parent_name'],
                        parent_phone=sm['parent_phone'],
                        telegram_chat_id=sm.get('telegram_chat_id'),
                        relationship=sm['parent_rel'],
                        is_verified=sm['parent_verified'],
                        verified_at=datetime.utcnow() if sm['parent_verified'] else None,
                        verified_by_warden_id=warden_user.id if sm['parent_verified'] else None
                    )
                    db.session.add(pc)

                # If student is OUTSIDE, add active movement
                if sm['mov'] == 'OUTSIDE':
                    mov = StudentMovement(
                        student_id=stu.id,
                        hostel_id=stu.hostel_id,
                        destination='MG Road Technical Book Center',
                        reason='Purchasing semester textbooks and reference manuals',
                        expected_return_at=datetime.utcnow() + timedelta(hours=2),
                        actual_exit_at=datetime.utcnow() - timedelta(minutes=45),
                        is_active=True
                    )
                    db.session.add(mov)
                    db.session.flush()

                    # SMS log
                    sms = MovementNotificationLog(
                        movement_id=mov.id,
                        recipient_phone=sm['parent_phone'],
                        message_type='exit_sms',
                        message_body=f"HostelHive Alert: Your ward {sm['name']} has left Tunga Hostel at {mov.actual_exit_at.strftime('%I:%M %p')}. Destination: {mov.destination}.",
                        gateway_provider='demo',
                        gateway_message_id=f"DEMO-{mov.id}",
                        delivery_status='DEMO_LOGGED',
                        error_message="Simulated gate dispatch logged."
                    )
                    db.session.add(sms)

        db.session.commit()
        print(f"  -> Seeded sample students with profiles and parent records.")

        # 6. Sample Complaints & AI Prioritization
        print("[HOSTELHIVE SEEDER] Seeding Complaints, AI Prioritization & Duplicate Clusters...")
        rahul = StudentProfile.query.filter_by(student_id='STU-2026-1001').first()
        gopal = EmployeeProfile.query.filter_by(employee_id='EMP-2026-0101').first()

        if rahul and Complaint.query.count() == 0:
            c1 = Complaint(
                complaint_code='CMP-2026-1001',
                student_id=rahul.id,
                hostel_id=1, # Krishna
                room_number='A-204',
                category='Electricity',
                title='Switchboard sparking and burning smell near desk',
                description='The 3-pin switchboard beside the study desk has continuous spark flashes whenever a laptop charger is plugged in. Noticeable plastic burning odor.',
                ai_priority='Highest Priority',
                ai_priority_reason='Possible electrical fire hazard requiring immediate human intervention and circuit disconnection.',
                final_priority='Highest Priority',
                priority_overridden_by_warden=False,
                status='Assigned',
                assigned_employee_id=gopal.id if gopal else None,
                deadline_hours=24,
                deadline_at=datetime.utcnow() + timedelta(hours=20)
            )
            db.session.add(c1)
            db.session.flush()

            h1 = ComplaintStatusHistory(
                complaint_id=c1.id,
                old_status='Submitted',
                new_status='Assigned',
                updated_by_user_id=warden_user.id,
                remarks='Assigned to Gopal Sharma (Senior Electrician) with urgent 24h deadline.'
            )
            db.session.add(h1)

            # Duplicate complaint in adjacent room for AI duplicate demo
            c2 = Complaint(
                complaint_code='CMP-2026-1002',
                student_id=rahul.id,
                hostel_id=1,
                room_number='A-205',
                category='Electricity',
                title='Electrical sparking in main socket panel',
                description='Main socket sparking intermittently when switching on room tube light in Room A-205.',
                ai_priority='Highest Priority',
                ai_priority_reason='High-voltage electrical arcing detected. Fire hazard alert.',
                final_priority='Highest Priority',
                status='Submitted',
                deadline_hours=24,
                deadline_at=datetime.utcnow() + timedelta(hours=24)
            )
            db.session.add(c2)
            db.session.flush()

            # Duplicate Suggestion
            dup = ComplaintDuplicateSuggestion(
                primary_complaint_id=c1.id,
                duplicate_complaint_id=c2.id,
                similarity_score=0.88,
                matching_reasons="Identical category 'Electricity'; Adjacent rooms A-204 & A-205 on 2nd Floor of Krishna Hostel; Shared phase wiring issue suspected.",
                status='suggested'
            )
            db.session.add(dup)

            # Wi-Fi complaint
            c3 = Complaint(
                complaint_code='CMP-2026-1003',
                student_id=rahul.id,
                hostel_id=1,
                room_number='A-204',
                category='Wi-Fi / Internet',
                title='Slow internet bandwidth on 2nd Floor corridor access point',
                description='Frequent packet drop and slow download speeds below 1 Mbps during evening study hours.',
                ai_priority='Medium Priority',
                ai_priority_reason='Utility service degradation affecting routine academic study.',
                final_priority='Medium Priority',
                status='Submitted',
                deadline_hours=48,
                deadline_at=datetime.utcnow() + timedelta(hours=48)
            )
            db.session.add(c3)

            # Resolved complaint with student rating
            c4 = Complaint(
                complaint_code='CMP-2026-1004',
                student_id=rahul.id,
                hostel_id=1,
                room_number='A-204',
                category='Plumbing',
                title='Bathroom sink tap dripping constantly',
                description='Water washer worn out, dripping approximately 1 drop per second.',
                ai_priority='Medium Priority',
                ai_priority_reason='Water conservation maintenance requirement.',
                final_priority='Medium Priority',
                status='Resolved',
                resolved_at=datetime.utcnow() - timedelta(days=1),
                student_rating=5,
                student_feedback='Promptly fixed by the plumber within 4 hours. Tap washer replaced.',
                resolution_remarks='Replaced 1/2 inch ceramic cartridge disc. Leak eliminated.'
            )
            db.session.add(c4)
            db.session.commit()
            print("  -> Seeded sample complaints, AI triage records, and duplicate suggestions.")

        # 7. Complete 7-Day Digital Mess Menu
        print("[HOSTELHIVE SEEDER] Seeding Complete 7-Day Digital Mess Menu (Mon-Sun, 4 Meals/Day)...")
        if MessMenu.query.count() == 0:
            today = datetime.utcnow().date()
            start_week = today - timedelta(days=today.weekday()) # Current week Monday
            end_week = start_week + timedelta(days=6)

            menu = MessMenu(
                week_start_date=start_week,
                week_end_date=end_week,
                is_published=True,
                published_by_warden_id=warden_user.id
            )
            db.session.add(menu)
            db.session.flush()

            days_schedule = {
                'Monday': {
                    'Breakfast': ('Idli, Medu Vada, Coconut Chutney, Piping Sambar, Tea / Filter Coffee', '7:30 AM - 9:30 AM', False),
                    'Lunch': ('Steamed Rice, South Indian Dal Tadka, Aloo Gobi Roast, Curd, Papad', '12:30 PM - 2:30 PM', False),
                    'Evening Snacks': ('Crispy Veg Samosa, Mint Chutney, Masala Chai', '5:00 PM - 6:30 PM', False),
                    'Dinner': ('Phulka Rotis, Paneer Butter Masala, Jeera Rice, Dal Fry, Fresh Salad', '7:30 PM - 9:30 PM', True)
                },
                'Tuesday': {
                    'Breakfast': ('Poori Bhaji, Suji Halwa, Tea / Coffee', '7:30 AM - 9:30 AM', False),
                    'Lunch': ('Rice, Rajma Masala, Bhindi Fry, Rasam, Buttermilk', '12:30 PM - 2:30 PM', False),
                    'Evening Snacks': ('Pav Bhaji, Lemon Wedges, Filter Coffee', '5:00 PM - 6:30 PM', False),
                    'Dinner': ('Chapati, Mixed Veg Curry, Vegetable Pulao, Curd Rice, Pickle', '7:30 PM - 9:30 PM', False)
                },
                'Wednesday': {
                    'Breakfast': ('Masala Dosa, Sambar, Tomato Chutney, Tea / Coffee', '7:30 AM - 9:30 AM', True),
                    'Lunch': ('Steamed Basmati Rice, Chole Masala, Bhature, Cucumber Raita', '12:30 PM - 2:30 PM', True),
                    'Evening Snacks': ('Bread Pakoda, Sweet Chutney, Hot Tea', '5:00 PM - 6:30 PM', False),
                    'Dinner': ('Tawa Rotis, Dal Makhani, Dum Aloo, Jeera Rice, Gulab Jamun (1 pc)', '7:30 PM - 9:30 PM', True)
                },
                'Thursday': {
                    'Breakfast': ('Poha with roasted peanuts, Sev, Upma, Coconut Chutney, Tea / Coffee', '7:30 AM - 9:30 AM', False),
                    'Lunch': ('Rice, Kadhi Pakoda, Baingan Bharta, Tomato Rasam, Curd', '12:30 PM - 2:30 PM', False),
                    'Evening Snacks': ('Bhel Puri, Masala Sundal, Coffee', '5:00 PM - 6:30 PM', False),
                    'Dinner': ('Phulka, Paneer Kolhapuri, Peas Pulao, Dal Tadka, Fruit Custard', '7:30 PM - 9:30 PM', False)
                },
                'Friday': {
                    'Breakfast': ('Uttapam with Onion & Tomato, Sambar, Chutney, Tea / Coffee', '7:30 AM - 9:30 AM', False),
                    'Lunch': ('Lemon Rice, Sambar Rice, Potato Roast, Curd, Fried Chillies', '12:30 PM - 2:30 PM', False),
                    'Evening Snacks': ('Veg Cutlet, Tomato Sauce, Ginger Tea', '5:00 PM - 6:30 PM', False),
                    'Dinner': ('Parathas, Malai Kofta, Kashmiri Pulao, Dal Fry, Ice Cream', '7:30 PM - 9:30 PM', True)
                },
                'Saturday': {
                    'Breakfast': ('Aloo Paratha with White Butter, Curd, Pickle, Tea / Coffee', '7:30 AM - 9:30 AM', True),
                    'Lunch': ('Veg Biryani, Mirchi Ka Salan, Onion Raita, Boiled Egg / Paneer Cube', '12:30 PM - 2:30 PM', True),
                    'Evening Snacks': ('Onion Pakoda, Green Chutney, Filter Coffee', '5:00 PM - 6:30 PM', False),
                    'Dinner': ('Rotis, Egg Curry / Mushroom Masala, Steamed Rice, Rasam', '7:30 PM - 9:30 PM', False)
                },
                'Sunday': {
                    'Breakfast': ('Chole Bhature, Sweet Lassi, Pickle, Tea / Coffee', '8:00 AM - 10:00 AM', True),
                    'Lunch': ('Special Sunday Thali: Paneer Tikka Masala, Dal Maharani, Jeera Rice, Naan, Gulab Jamun', '12:30 PM - 2:30 PM', True),
                    'Evening Snacks': ('Corn Chaat, Biscuits, Masala Tea', '5:00 PM - 6:30 PM', False),
                    'Dinner': ('Light Khichdi / Phulka, Aloo Methi, Tomato Soup, Fruit Salad', '7:30 PM - 9:30 PM', False)
                }
            }

            for day_name, meals in days_schedule.items():
                for m_type, (items, timings, is_spec) in meals.items():
                    item = MessMenuItem(
                        menu_id=menu.id,
                        day_of_week=day_name,
                        meal_type=m_type,
                        items_text=items,
                        timing_text=timings,
                        is_special=is_spec
                    )
                    db.session.add(item)

            # Sample Student Food Feedback
            feedbacks_sample = [
                (rahul.id, 1, today, 'Breakfast', 5, 'taste', 'Crispy vadas and hot sambar, excellent breakfast today!'),
                (rahul.id, 1, today - timedelta(days=1), 'Dinner', 2, 'quantity', 'Paneer curry ran out before 9:00 PM. Refills were delayed.'),
                (rahul.id, 1, today - timedelta(days=2), 'Lunch', 4, 'quality', 'Good taste, fresh curd and crisp papad served.'),
                (rahul.id, 1, today - timedelta(days=3), 'Dinner', 3, 'hygiene', 'Dining hall tables needed quicker wiping between batches.')
            ]
            for s_id, h_id, m_date, m_type, rat, cat, comm in feedbacks_sample:
                fb = MessFeedback(
                    student_id=s_id,
                    hostel_id=h_id,
                    meal_date=m_date,
                    meal_type=m_type,
                    rating=rat,
                    category=cat,
                    comments=comm
                )
                db.session.add(fb)

            db.session.commit()
            print("  -> Seeded 7-day digital menu (28 meal entries) and student food feedbacks.")

        # 8. Lost & Found Items & AI Matches
        print("[HOSTELHIVE SEEDER] Seeding Lost & Found Items and Vision AI Matches...")
        if LostFoundItem.query.count() == 0 and rahul:
            l1 = LostFoundItem(
                report_type='lost',
                student_id=rahul.id,
                item_name='Black Leather Tommy Hilfiger Wallet',
                category='Wallets',
                description='Lost black bi-fold leather wallet with college ID card and room key inside.',
                location='Krishna Hostel Central Lawn / Mess Corridor',
                event_date=datetime.utcnow().date() - timedelta(days=1),
                color='Black',
                brand='Tommy Hilfiger',
                distinguishing_marks='Small metal logo on bottom right corner; scratch on interior card flap',
                status='matched'
            )
            db.session.add(l1)
            db.session.flush()

            # Found item reported by warden staff
            f1 = LostFoundItem(
                report_type='found',
                student_id=rahul.id,
                item_name='Black Leather Bi-fold Wallet',
                category='Wallets',
                description='Found near dining hall water dispenser. Contains room key and student ID badge.',
                location='Mess Corridor Water Station',
                event_date=datetime.utcnow().date(),
                color='Black',
                brand='Tommy Hilfiger',
                distinguishing_marks='Metallic emblem on corner with brass room key',
                status='matched'
            )
            db.session.add(f1)
            db.session.flush()

            # AI Analysis record
            l_ai = LostFoundAiAnalysis(
                item_id=l1.id,
                detected_object_type='Bi-fold Wallet',
                detected_category='Wallets',
                detected_color='Black',
                detected_brand='Tommy Hilfiger',
                detected_shape='Rectangular Bi-fold',
                features_summary='Black leather texture with polished badge and key pouch'
            )
            db.session.add(l_ai)

            # Match suggestion
            match = LostFoundMatch(
                lost_item_id=l1.id,
                found_item_id=f1.id,
                match_confidence='Strong Match',
                match_score=94.5,
                matching_reasons="Identical category 'Wallets'; Matching color 'Black'; Matching brand 'Tommy Hilfiger'; Location proximity (Krishna Mess area); Timeline 24h compatibility.",
                status='suggested'
            )
            db.session.add(match)
            db.session.commit()
            print("  -> Seeded Lost & Found items with AI vision metadata and reciprocal match.")

        # 9. Predictive Maintenance & Announcements
        print("[HOSTELHIVE SEEDER] Seeding Predictive Maintenance Insights & Announcements...")
        if MaintenanceInsight.query.count() == 0:
            mi1 = MaintenanceInsight(
                hostel_id=1, # Krishna
                equipment_name='Main Water Pump Unit 2',
                category='Water Supply',
                incident_count=4,
                risk_level='High',
                observation_summary='Krishna Hostel recorded 4 water pump maintenance requests in the last 45 days (bearing noise, capacitor failure, and impeller blockage).',
                preventive_recommendation='Schedule a comprehensive preventive inspection and overhaul of Main Water Pump Unit 2 before peak summer demand.',
                is_actioned=False
            )
            mi2 = MaintenanceInsight(
                hostel_id=2, # Tunga
                equipment_name='2nd Floor MCB Corridor Panel',
                category='Electricity',
                incident_count=3,
                risk_level='Moderate',
                observation_summary='Tunga Hostel corridor circuit breaker tripped 3 times under peak evening study load.',
                preventive_recommendation='Inspect load balance across 3-phase circuits and replace fatigued 32A MCB switch.',
                is_actioned=False
            )
            db.session.add_all([mi1, mi2])

        if Announcement.query.count() == 0:
            a1 = Announcement(
                title='Annual Hostel Inter-Hive Sports & Cultural Meet 2026',
                description='Registrations open for Krishna, Tunga, Bhadra, and Sharavathi hostels. Cricket, Badminton, Chess, and Debate tourneys start this Saturday.',
                category='Events',
                hostel_id=None, # All hostels
                publication_date=datetime.utcnow().date(),
                is_active=True,
                created_by_warden_id=warden_user.id
            )
            a2 = Announcement(
                title='Routine Water Tank Cleaning & Sanitization Schedule',
                description='Overhead tanks in Krishna and Tunga will undergo hyper-chlorination between 10:00 AM and 2:00 PM on Wednesday. Normal supply resumes by 3:00 PM.',
                category='Maintenance',
                hostel_id=1,
                publication_date=datetime.utcnow().date(),
                is_active=True,
                created_by_warden_id=warden_user.id
            )
            db.session.add_all([a1, a2])

        db.session.commit()
        print("  -> Seeded predictive maintenance insights and campus announcements.")

        # 12. System Settings & AI Modules (Founder Control)
        if SystemSetting.query.count() == 0:
            print("[HOSTELHIVE SEEDER] Seeding System Settings...")
            sys_settings = [
                ('maintenance_mode', 'false', 'general', 'Master system maintenance mode switch'),
                ('sms_provider', 'demo', 'sms', 'SMS notification provider (demo, twilio, msg91)'),
                ('gemini_model', 'gemini-3.8-flash', 'ai', 'Active Google Gemini API foundation model'),
                ('parent_sms_enabled', 'true', 'sms', 'Automatic parent SMS alerts for gate movements'),
                ('complaint_escalation_hours', '48', 'hostel', 'Default SLA window before complaints are flagged overdue'),
                ('auto_fake_flagging', 'true', 'ai', 'Automatically route suspicious complaints to warden verification queue')
            ]
            for k, val, cat, desc in sys_settings:
                db.session.add(SystemSetting(setting_key=k, setting_value=val, category=cat, description=desc, updated_by_user_id=founder_user.id if founder_user else None))
            db.session.commit()

        if AiModuleSetting.query.count() == 0:
            print("[HOSTELHIVE SEEDER] Seeding AI Module Settings...")
            ai_modules = [
                ('complaint_priority', 'AI Complaint Prioritization', 'Triages emergency vs routine maintenance into High/Medium/Low priority levels with reasoning', True),
                ('fake_complaint_detection', 'AI Fake & Suspicious Complaint Detection', 'Analyzes complaints for contradictions, spam, and anomalies with warden verification routing', True),
                ('duplicate_detection', 'AI Duplicate Complaint Clustering', 'Cross-references complaints across rooms and blocks to group duplicate incidents', True),
                ('employee_assignment', 'AI Smart Staff Assignment', 'Recommends technicians based on trade qualifications, skills, and current live workload', True),
                ('predictive_maintenance', 'AI Predictive Maintenance Risk Engine', 'Forecasts equipment failures and infrastructure wear from historical repair frequencies', True),
                ('hive_mate', 'HiveMate AI Student Assistant', 'Resident conversational chatbot answering mess menu, complaints, and rules queries', True),
                ('lost_found_matching', 'AI Lost & Found Matching Engine', 'Semantically matches lost items with discovered articles and computes similarity scores', True),
                ('mess_feedback_ai', 'AI Mess & Food Quality Intelligence', 'Synthesizes meal ratings, hygiene flags, and student comments into actionable mess reports', True),
                ('warden_report_ai', 'AI Warden Intelligence & Operational Reports', 'Generates weekly and monthly operational executive summaries for hostel administration', True)
            ]
            for code, name, desc, enabled in ai_modules:
                db.session.add(AiModuleSetting(module_code=code, display_name=name, description=desc, is_enabled=enabled, model_override='gemini-3.8-flash'))
            db.session.commit()

        print("==================================================================")
        print("  HOSTELHIVE DATABASE SEEDING COMPLETED SUCCESSFULLY!")
        print("==================================================================")
        print("DEMO LOGIN CREDENTIALS:")
        print("  0. FOUNDER CONSOLE: /owner-console/login (Private Owner Portal)")
        print("     Email          : founder@hostelhive.internal")
        print("     Password       : Founder@2026!")
        print("  1. WARDEN PORTAL  : /warden/login")
        print("     Email          : warden@hostelhive.edu")
        print("     Password       : Warden@123")
        print("  2. STUDENT PORTAL : /student/login")
        print("     Student ID/USN : STU-2026-1001  (or email: rahul.sharma@hostelhive.edu)")
        print("     Password       : Student@123")
        print("  3. EMPLOYEE PORTAL: /employee/login")
        print("     Employee ID    : EMP-2026-0101  (or email: electrician.krishna@hostelhive.edu)")
        print("     Password       : Staff@123")
        print("==================================================================")

if __name__ == '__main__':
    seed_database()
