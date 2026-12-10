import os
from flask import Flask, send_from_directory, render_template, request, jsonify, flash, redirect, url_for, abort
from flask_login import login_required, current_user
from flask_wtf.csrf import CSRFError
from config import Config, BASE_DIR
from app.extensions import db, login_manager, csrf

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure Uploads directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)

    # Initialize Security: SQLite WAL Concurrency, Anti-Flood Rate Limiting & OWASP Headers
    from app.services.security_service import init_security
    init_security(app, db)

    # Register Blueprints
    from app.landing.routes import landing_bp
    from app.auth.routes import auth_bp
    from app.student.routes import student_bp
    from app.parent.routes import parent_bp
    from app.warden.routes import warden_bp
    from app.employee.routes import employee_bp
    from app.complaints.routes import complaints_bp
    from app.mess.routes import mess_bp
    from app.lost_found.routes import lost_found_bp
    from app.hive_mate.routes import hive_mate_bp
    from app.reports.routes import reports_bp
    from app.founder import founder_bp

    app.register_blueprint(landing_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp, url_prefix='/student')
    app.register_blueprint(parent_bp, url_prefix='/parent')
    app.register_blueprint(warden_bp, url_prefix='/warden')
    app.register_blueprint(employee_bp, url_prefix='/employee')
    app.register_blueprint(complaints_bp, url_prefix='/complaints')
    app.register_blueprint(mess_bp, url_prefix='/mess')
    app.register_blueprint(lost_found_bp, url_prefix='/lost-found')
    app.register_blueprint(hive_mate_bp, url_prefix='/hivemate')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(founder_bp, url_prefix='/owner-console')

    # Auto-migration check: ensure parent_contacts has user_id and telegram_chat_id columns
    try:
        with app.app_context():
            from sqlalchemy import inspect, text
            inspector = inspect(db.engine)
            if 'parent_contacts' in inspector.get_table_names():
                cols = [c['name'] for c in inspector.get_columns('parent_contacts')]
                with db.engine.connect() as conn:
                    if 'user_id' not in cols:
                        conn.execute(text('ALTER TABLE parent_contacts ADD COLUMN user_id INTEGER;'))
                    if 'telegram_chat_id' not in cols:
                        conn.execute(text('ALTER TABLE parent_contacts ADD COLUMN telegram_chat_id VARCHAR(50);'))
                    if 'telegram_setup_required' not in cols:
                        conn.execute(text('ALTER TABLE parent_contacts ADD COLUMN telegram_setup_required BOOLEAN NOT NULL DEFAULT 0;'))
                    conn.commit()
    except Exception:
        pass

    # Start Telegram 1-Tap Auto-Link Background Listener (only in running server mode, skipped in tests)
    if not app.config.get('TESTING'):
        try:
            from app.services.sms_service import TelegramService
            TelegramService.start_background_polling(app)
        except Exception:
            pass

    # PWA Service Worker & Web Manifest at root scope
    @app.route('/sw.js')
    def service_worker():
        resp = send_from_directory(os.path.join(app.root_path, 'static', 'js'), 'sw.js', mimetype='application/javascript')
        resp.headers['Service-Worker-Allowed'] = '/'
        resp.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
        return resp

    @app.route('/manifest.webmanifest')
    def web_manifest():
        return send_from_directory(os.path.join(app.root_path, 'static'), 'manifest.webmanifest', mimetype='application/manifest+json')

    # Founder route alias
    @app.route('/founder')
    def founder_alias():
        from flask import redirect, url_for
        return redirect(url_for('founder.login'))

    # Serve uploaded media files (authenticated access only; force download on non-image files)
    @app.route('/uploads/<path:filename>')
    @login_required
    def uploaded_file(filename):
        if current_user.role == 'student':
            profile = getattr(current_user, 'student_profile', None)
            if not profile or profile.approval_status != 'approved':
                abort(403)
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        safe_inline_images = {'png', 'jpg', 'jpeg', 'webp'}
        return send_from_directory(
            app.config['UPLOAD_FOLDER'],
            filename,
            as_attachment=(ext not in safe_inline_images)
        )

    # Global Template Context Processor
    @app.context_processor
    def inject_global_data():
        from datetime import datetime
        from flask_login import current_user
        from app.models import Notification, Hostel, StudentProfile, StudentMovement, Complaint, Task
        
        unread_count = 0
        sidebar_badges = {
            'pending_registrations': 0,
            'overdue_count': 0,
            'highest_priority_complaints': 0,
            'pending_verifications_count': 0,
            'worker_done_count': 0,
            'employee_pending_tasks_count': 0,
        }

        if current_user.is_authenticated:
            try:
                unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
            except Exception:
                unread_count = 0

            role = getattr(current_user, 'role', None)
            if role == 'warden':
                try:
                    sidebar_badges['pending_registrations'] = StudentProfile.query.filter_by(approval_status='pending').count()
                    sidebar_badges['overdue_count'] = StudentMovement.query.filter(
                        StudentMovement.is_active == True,
                        StudentMovement.expected_return_at < datetime.now()
                    ).count()
                    sidebar_badges['highest_priority_complaints'] = Complaint.query.filter_by(final_priority='Highest Priority').count()
                    sidebar_badges['pending_verifications_count'] = Complaint.query.filter(
                        Complaint.verification_status.in_(['Pending Verification', 'Needs Info', 'Physical Inspection'])
                    ).count()
                    sidebar_badges['worker_done_count'] = Complaint.query.filter(
                        Complaint.status != 'Resolved',
                        Complaint.status != 'Declined'
                    ).count()
                except Exception:
                    pass
            elif role == 'employee':
                try:
                    emp = getattr(current_user, 'employee_profile', None)
                    if emp:
                        sidebar_badges['employee_pending_tasks_count'] = Task.query.filter(
                            Task.employee_id == emp.id,
                            Task.status.in_(['Assigned', 'Accepted', 'In Progress'])
                        ).count()
                except Exception:
                    pass
                
        all_hostels = []
        try:
            all_hostels = Hostel.query.all()
        except Exception:
            pass

        return {
            'app_name': 'HOSTELHIVE',
            'app_tagline': 'Intelligent Campus Living',
            'unread_notifications_count': unread_count,
            'all_hostels': all_hostels,
            'current_year': 2026,
            'show_demo_credentials': app.config.get('SHOW_DEMO_CREDENTIALS', False),
            **sidebar_badges
        }

    @app.errorhandler(CSRFError)
    def handle_csrf_error(e):
        if request.is_json or request.path.startswith('/hivemate/ask') or '/api/' in request.path:
            return jsonify({'error': 'Security token missing or expired. Please refresh the page.'}), 400
        flash('Your security session token expired or was invalid. Please submit the form again.', 'warning')
        return render_template('errors/403.html'), 400

    # Error Handlers
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template('errors/500.html'), 500

    return app
