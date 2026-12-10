import os
from app import create_app
from app.extensions import db
from app.models import Hostel, Branch

app = create_app()

def init_db_on_startup():
    with app.app_context():
        try:
            db.create_all()
            
            # Seed 4 mandatory hostels if empty
            if Hostel.query.count() == 0:
                print("[HOSTELHIVE] Initializing 4 core residential hostels...")
                h1 = Hostel(id=1, name='Krishna', code='KRI', description='Krishna Senior Boys Hostel & Blocks A-C', capacity=250, warden_name='Dr. Ramesh Rao', contact_number='+91 98450 11001')
                h2 = Hostel(id=2, name='Tunga', code='TUN', description='Tunga Junior Boys Hostel & Blocks D-F', capacity=200, warden_name='Dr. Ramesh Rao', contact_number='+91 98450 11001')
                h3 = Hostel(id=3, name='Bhadra', code='BHA', description='Bhadra Engineering Boys Hostel & Blocks G-H', capacity=220, warden_name='Dr. Ramesh Rao', contact_number='+91 98450 11001')
                h4 = Hostel(id=4, name='Sharavathi', code='SHA', description='Sharavathi Technology Boys Hostel & Blocks A-E', capacity=300, warden_name='Dr. Ramesh Rao', contact_number='+91 98450 11001')
                db.session.add_all([h1, h2, h3, h4])
                db.session.commit()
                print("[HOSTELHIVE] Hostels initialized (All Boys Hostels): Krishna, Tunga, Bhadra, Sharavathi.")

            # Seed academic branches if empty
            if Branch.query.count() == 0:
                print("[HOSTELHIVE] Initializing academic branches...")
                branches_data = [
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
                for bid, bcode, bname in branches_data:
                    b = Branch(id=bid, code=bcode, name=bname)
                    db.session.add(b)
                db.session.commit()
                print("[HOSTELHIVE] Academic branches initialized.")
        except Exception as e:
            print(f"[HOSTELHIVE STARTUP NOTICE] DB auto-creation info: {e}")

if __name__ == '__main__':
    import socket
    init_db_on_startup()
    local_ip = '127.0.0.1'
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
        s.close()
    except Exception:
        pass

    is_production = os.getenv('FLASK_ENV', 'development').lower() == 'production'
    is_debug = (not is_production) and os.getenv('FLASK_DEBUG', '0').lower() in ('1', 'true', 't')
    bind_host = os.getenv('HOST', '127.0.0.1' if is_production else '0.0.0.0')
    port = int(os.getenv('PORT', 5000))

    print("==================================================================")
    print("  HOSTELHIVE — Intelligent Campus Living (All Boys Hostels)")
    print(f"  Local Machine    : http://127.0.0.1:{port}")
    print(f"  Mobile / Tablet  : http://{local_ip}:{port}  (Any device on Wi-Fi)")
    print("==================================================================")
    app.run(host=bind_host, port=port, debug=is_debug)
