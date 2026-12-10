import os
import re
import secrets
import time
import threading
from collections import deque
from urllib.parse import urlparse, urljoin
from flask import request, abort, render_template
from sqlalchemy import event
from sqlalchemy.engine import Engine
from werkzeug.utils import secure_filename


IMAGE_UPLOAD_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}


def is_safe_redirect_url(target):
    """Ensure redirect targets stay strictly on the same scheme/host (blocks open redirects)."""
    if not target or not isinstance(target, str):
        return False
    stripped = target.strip()
    if stripped.startswith('//') or '\\' in stripped:
        return False
    ref_url = urlparse(request.host_url)
    test_url = urlparse(urljoin(request.host_url, stripped))
    return test_url.scheme in ('http', 'https') and ref_url.netloc == test_url.netloc


def get_safe_redirect_target(candidate_url, fallback_url):
    """Return candidate_url if same-origin safe, otherwise fallback_url."""
    if is_safe_redirect_url(candidate_url):
        return candidate_url.strip()
    return fallback_url


def validate_password_strength(password):
    """Enforce baseline password complexity (>= 8 chars, at least 1 letter and 1 digit)."""
    if not password or len(password) < 8:
        return False, 'Password must be at least 8 characters long.'
    if not re.search(r'[A-Za-z]', password) or not re.search(r'\d', password):
        return False, 'Password must contain at least one letter and one number.'
    return True, ''


def save_verified_upload(file_storage, prefix, upload_folder, allowed_extensions=None):
    """
    Validate extension and file magic/image integrity before saving an uploaded file.
    Returns (saved_path, public_url) or raises ValueError with a user-safe reason.
    """
    if not file_storage or not file_storage.filename:
        return None, None

    orig_name = file_storage.filename.strip()
    if '.' not in orig_name:
        raise ValueError('Uploaded file must include a valid file extension (PNG, JPG, JPEG, or WEBP).')

    ext = orig_name.rsplit('.', 1)[1].lower()
    allowed = set(allowed_extensions or IMAGE_UPLOAD_EXTENSIONS)
    if ext not in allowed:
        allowed_str = ', '.join(sorted(e.upper() for e in allowed))
        raise ValueError(f'Unsupported file type ".{ext}". Allowed formats: {allowed_str}.')

    if ext in IMAGE_UPLOAD_EXTENSIONS:
        try:
            from PIL import Image
            file_storage.stream.seek(0)
            with Image.open(file_storage.stream) as img:
                img.verify()
            file_storage.stream.seek(0)
        except Exception:
            raise ValueError('Uploaded file could not be verified as a valid image.')

    safe_prefix = secure_filename(prefix) or 'file'
    safe_name = f"{safe_prefix}_{int(time.time())}_{secrets.token_hex(6)}.{ext}"
    os.makedirs(upload_folder, exist_ok=True)
    save_path = os.path.join(str(upload_folder), safe_name)
    file_storage.save(save_path)
    return save_path, f"/uploads/{safe_name}"

def sanitize_csv_cell(value):
    """Neutralize CSV/spreadsheet formula injection characters (=, +, -, @, tab, CR)."""
    if value is None:
        return ''
    text = str(value)
    if text and text[0] in ('=', '+', '-', '@', '\t', '\r'):
        return "'" + text
    return text


class RateLimiter:
    """Thread-safe, sliding-window rate limiter to protect against flooding, DoS, AI drain, and brute-force attacks."""
    def __init__(self):
        self._lock = threading.Lock()
        self._requests = {}       # ip -> deque of timestamps
        self._login_attempts = {} # ip -> deque of timestamps
        self._ai_attempts = {}    # ip -> deque of timestamps
        self._last_cleanup = time.time()

    @staticmethod
    def _purge_bucket(bucket, cutoff):
        for key in list(bucket.keys()):
            dq = bucket[key]
            while dq and dq[0] < cutoff:
                dq.popleft()
            if not dq:
                del bucket[key]

    @staticmethod
    def _enforce_bucket(bucket, key, limit, now, window_sec=60):
        dq = bucket.setdefault(key, deque())
        cutoff = now - window_sec
        while dq and dq[0] < cutoff:
            dq.popleft()
        if len(dq) >= limit:
            return False
        dq.append(now)
        return True

    def _cleanup_old_records(self, now):
        """Periodically purges timestamps older than 60 seconds to conserve memory."""
        if now - self._last_cleanup < 30:
            return
        self._last_cleanup = now
        cutoff = now - 60
        for bucket in (self._requests, self._login_attempts, self._ai_attempts):
            self._purge_bucket(bucket, cutoff)

    @staticmethod
    def _client_ip(app):
        if app.config.get('TRUST_PROXY_HEADERS', False):
            fwd = request.headers.get('X-Forwarded-For', '')
            if fwd:
                return fwd.split(',')[0].strip()
        return request.remote_addr or '127.0.0.1'

    def check_rate_limit(self, app):
        """Checks if current request exceeds rate limits. Skips static assets and testing mode."""
        if app.config.get('TESTING'):
            return None

        path = request.path
        if path.startswith('/static') or path.startswith('/uploads') or path == '/favicon.ico':
            return None

        ip = self._client_ip(app)
        now = time.time()

        with self._lock:
            self._cleanup_old_records(now)

            # 1. Strict limit for auth, registration & password-reset endpoints (max 15 POST / minute / IP)
            is_auth_post = request.method == 'POST' and (
                '/login' in path
                or '/auth' in path
                or '/forgot-password' in path
                or '/reset-password' in path
                or '/student/register' in path
            )
            if is_auth_post and not self._enforce_bucket(self._login_attempts, ip, 15, now):
                return abort(429, description="Too many authentication attempts. Please wait 60 seconds.")

            # 2. AI & high-cost submission endpoints (max 20 POST / minute / IP)
            is_ai_or_costly_post = request.method == 'POST' and (
                path.startswith('/hivemate/ask')
                or path.startswith('/complaints/student/submit')
                or path.startswith('/lost-found/report')
                or path.startswith('/mess/warden/generate-ai-report')
                or path.startswith('/reports/warden/intelligence/generate')
            )
            if is_ai_or_costly_post and not self._enforce_bucket(self._ai_attempts, ip, 20, now):
                return abort(429, description="Too many AI or submission requests. Please wait a moment.")

            # 3. General traffic flood limit (max 180 requests / minute / IP)
            if not self._enforce_bucket(self._requests, ip, 180, now):
                return abort(429, description="Rate limit exceeded. Please slow down.")

        return None

rate_limiter = RateLimiter()

def init_security(app, db):
    """Initializes SQLite concurrency (WAL mode), rate limiting, and HTTP security headers."""
    # 1. SQLite Concurrency (WAL Mode + 10s Busy Timeout + 64MB Cache)
    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_connection, connection_record):
        try:
            import sqlite3
            if isinstance(dbapi_connection, sqlite3.Connection):
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA journal_mode=WAL;")
                cursor.execute("PRAGMA busy_timeout=10000;")
                cursor.execute("PRAGMA synchronous=NORMAL;")
                cursor.execute("PRAGMA cache_size=-64000;")
                cursor.close()
        except Exception:
            pass

    # 2. Request Rate Limiting Pre-Hook
    @app.before_request
    def apply_rate_limiting():
        return rate_limiter.check_rate_limit(app)

    # 3. HTTP Security Headers Post-Hook (OWASP Compliant)
    @app.after_request
    def apply_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['Permissions-Policy'] = 'camera=(), microphone=(self), geolocation=()'
        response.headers['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com https://cdn.jsdelivr.net data:; "
            "img-src 'self' data: blob: https://api.qrserver.com; "
            "connect-src 'self' https://cdn.jsdelivr.net; "
            "manifest-src 'self'; "
            "worker-src 'self'; "
            "object-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'; "
            "frame-ancestors 'self'"
        )
        if request.is_secure or app.config.get('SESSION_COOKIE_SECURE'):
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        
        # Prevent caching on authenticated portals so back button doesn't leak private session data
        if request.path.startswith(('/student', '/parent', '/warden', '/employee', '/owner-console')):
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response.headers['Pragma'] = 'no-cache'
        return response

    # 4. Error handler for 429
    @app.errorhandler(429)
    def rate_limit_exceeded(e):
        return render_template('errors/429.html'), 429
