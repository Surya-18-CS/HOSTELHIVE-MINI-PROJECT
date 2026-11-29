import os
from flask import Flask, send_from_directory, render_template
from config import Config, BASE_DIR
from app.extensions import db, login_manager

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure Uploads directory exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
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

    # Founder route alias
    @app.route('/founder')
    def founder_alias():
        from flask import redirect, url_for
        return redirect(url_for('founder.login'))

    # Serve uploaded media files
    @app.route('/uploads/<filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

    # Global Template Context Processor
    @app.context_processor
    def inject_global_data():
        from flask_login import current_user
        from app.models import Notification, Hostel
        
        unread_count = 0
        if current_user.is_authenticated:
            try:
                unread_count = Notification.query.filter_by(user_id=current_user.id, is_read=False).count()
            except Exception:
                unread_count = 0
                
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
            'current_year': 2026
        }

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
