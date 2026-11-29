import time
import threading
from collections import deque
from flask import request, abort, render_template
from sqlalchemy import event
from sqlalchemy.engine import Engine

class RateLimiter:
    """Thread-safe, sliding-window rate limiter to protect against flooding, DoS, and brute-force attacks."""
    def __init__(self):
        self._lock = threading.Lock()
        self._requests = {}       # ip -> deque of timestamps
        self._login_attempts = {} # ip -> deque of timestamps
        self._last_cleanup = time.time()

    def _cleanup_old_records(self, now):
        """Periodically purges timestamps older than 60 seconds to conserve memory."""
        if now - self._last_cleanup < 30:
            return
        self._last_cleanup = now
        cutoff = now - 60
        for ip in list(self._requests.keys()):
            while self._requests[ip] and self._requests[ip][0] < cutoff:
                self._requests[ip].popleft()
            if not self._requests[ip]:
                del self._requests[ip]

        for ip in list(self._login_attempts.keys()):
            while self._login_attempts[ip] and self._login_attempts[ip][0] < cutoff:
                self._login_attempts[ip].popleft()
            if not self._login_attempts[ip]:
                del self._login_attempts[ip]

    def check_rate_limit(self, app):
        """Checks if current request exceeds rate limits. Skips static assets and testing mode."""
        if app.config.get('TESTING'):
            return None

        path = request.path
        # Exclude static assets, uploads, and health checks from rate limiting
        if path.startswith('/static') or path.startswith('/uploads') or path == '/favicon.ico':
            return None

        ip = request.headers.get('X-Forwarded-For', request.remote_addr or '127.0.0.1').split(',')[0].strip()
        now = time.time()

        with self._lock:
            self._cleanup_old_records(now)

            # 1. Strict limit for authentication & sensitive endpoints (max 15 attempts / minute per IP)
            is_auth_post = request.method == 'POST' and ('/login' in path or '/auth' in path)
            if is_auth_post:
                if ip not in self._login_attempts:
                    self._login_attempts[ip] = deque()
                while self._login_attempts[ip] and self._login_attempts[ip][0] < now - 60:
                    self._login_attempts[ip].popleft()

                if len(self._login_attempts[ip]) >= 15:
                    return abort(429, description="Too many login attempts. Please wait 60 seconds.")
                self._login_attempts[ip].append(now)

            # 2. General traffic flood limit (max 180 requests / minute per IP)
            if ip not in self._requests:
                self._requests[ip] = deque()
            while self._requests[ip] and self._requests[ip][0] < now - 60:
                self._requests[ip].popleft()

            if len(self._requests[ip]) >= 180:
                return abort(429, description="Rate limit exceeded. Please slow down.")
            self._requests[ip].append(now)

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
        response.headers['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
        
        # Prevent caching on authenticated portals so back button doesn't leak private session data
        if request.path.startswith(('/student', '/parent', '/warden', '/employee', '/owner-console')):
            response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
            response.headers['Pragma'] = 'no-cache'
        return response

    # 4. Error handler for 429
    @app.errorhandler(429)
    def rate_limit_exceeded(e):
        return render_template('errors/429.html'), 429
