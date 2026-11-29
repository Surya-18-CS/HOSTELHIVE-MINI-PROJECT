import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env', override=True)

def get_database_uri():
    if os.getenv('USE_SQLITE', 'False').lower() in ('true', '1', 't'):
        return f"sqlite:///{BASE_DIR / 'hostelhive.db'}"
        
    mysql_uri = os.getenv('DATABASE_URL', 'mysql+pymysql://root:password@localhost:3306/hostelhive_db')
    
    # Check if local MySQL port 3306 is open
    try:
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.8)
        res = s.connect_ex(('127.0.0.1', 3306))
        s.close()
        if res == 0:
            return mysql_uri
    except Exception:
        pass
        
    return f"sqlite:///{BASE_DIR / 'hostelhive.db'}"

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'hostelhive_secret_key_2026_default')
    
    # Database Configuration
    # Uses MySQL 8 when available; smoothly uses local SQLite when MySQL is offline
    SQLALCHEMY_DATABASE_URI = get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 280,
    } if 'mysql' in SQLALCHEMY_DATABASE_URI else {}

    # Uploads
    UPLOAD_FOLDER = BASE_DIR / 'uploads'
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024)) # 16 MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'pdf'}
    
    # AI Config
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    GEMINI_MODEL = os.getenv('GEMINI_MODEL', 'gemini-3.5-flash')
    
    # Alert Notification Gateway Config (Dedicated to Telegram Bot)
    SMS_PROVIDER = 'telegram'
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '')
    TELEGRAM_DEFAULT_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', os.getenv('TELEGRAM_DEFAULT_CHAT_ID', ''))
    
    # Session & Security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = 86400 # 24 hours
