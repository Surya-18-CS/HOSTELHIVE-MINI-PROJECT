import os
import secrets
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / '.env', override=True)

_IS_PROD = os.getenv('FLASK_ENV', 'development').lower() == 'production'


def _load_secret_key():
    env_key = os.getenv('SECRET_KEY', '').strip()
    if not env_key or env_key == 'hostelhive_secret_key_2026_default':
        if _IS_PROD:
            raise RuntimeError('SECRET_KEY environment variable must be configured with a strong secret in production.')
        return secrets.token_hex(32)
    return env_key


def get_database_uri():
    if os.getenv('USE_SQLITE', 'False').lower() in ('true', '1', 't'):
        return f"sqlite:///{BASE_DIR / 'hostelhive.db'}"
        
    mysql_uri = os.getenv('DATABASE_URL', '').strip()
    if mysql_uri and 'mysql' in mysql_uri:
        # Check if local MySQL port 3306 is open when targeting localhost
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
    SECRET_KEY = _load_secret_key()
    
    # Database Configuration
    # Uses MySQL 8 when configured & available; falls back to local SQLite
    SQLALCHEMY_DATABASE_URI = get_database_uri()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 280,
    } if 'mysql' in SQLALCHEMY_DATABASE_URI else {}

    # Uploads
    UPLOAD_FOLDER = BASE_DIR / 'uploads'
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024)) # 16 MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}
    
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
    SESSION_COOKIE_SECURE = os.getenv('SESSION_COOKIE_SECURE', 'True' if _IS_PROD else 'False').lower() in ('true', '1', 't')
    REMEMBER_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_SAMESITE = 'Lax'
    REMEMBER_COOKIE_SECURE = SESSION_COOKIE_SECURE
    PERMANENT_SESSION_LIFETIME = 86400 # 24 hours
    WTF_CSRF_TIME_LIMIT = 3600        # 1 hour CSRF token validity
    SHOW_DEMO_CREDENTIALS = os.getenv('SHOW_DEMO_CREDENTIALS', 'False' if _IS_PROD else 'True').lower() in ('true', '1', 't')
