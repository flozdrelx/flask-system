import os
import secrets
from datetime import timedelta
from dotenv import load_dotenv
from flask import Flask
from app.database.db import close_db, init_db
from app.routes.auth import auth_bp, limiter
from app.routes.dashboard import dashboard_bp
from flask_wtf.csrf import CSRFProtect

def create_app():
    load_dotenv()

    app = Flask(__name__)
    secret_key = os.getenv('SECRET_KEY')
    production = os.getenv('FLASK_ENV') == 'production'

    if production and (not secret_key or secret_key == 'your_secret_key_here'):
        raise RuntimeError('Set a strong SECRET_KEY before running in production.')

    app.secret_key = secret_key or secrets.token_urlsafe(32)

    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SECURE'] = production
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)
    app.config['WTF_CSRF_TIME_LIMIT'] = 3600
    app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024

    CSRFProtect(app)
    limiter.init_app(app)

    app.config['DATABASE'] = os.path.join(
        app.root_path,
        'database',
        'database.db',
    )

    os.makedirs(os.path.dirname(app.config['DATABASE']), exist_ok=True)

    init_db(app)
    app.teardown_appcontext(close_db)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)

    @app.after_request
    def set_security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response.headers['Permissions-Policy'] = 'geolocation=(), microphone=(), camera=()'
        response.headers['Cache-Control'] = 'no-store'
        return response

    return app