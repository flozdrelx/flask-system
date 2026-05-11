from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError
from werkzeug.security import check_password_hash
from app.database.db import get_db, new_uuid
from app.utils.validator import Validate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from time import time

login_attempts = {}
MAX_LOGIN_ATTEMPTS = 5
LOGIN_LOCKOUT_SECONDS = 300
password_hasher = PasswordHasher()

auth_bp = Blueprint('auth', __name__)

limiter = Limiter(
    get_remote_address,
    storage_uri='memory://',
)

INVALID_MSG = (
    'Invalid {}. Use 4-19 printable characters with no spaces.'
)
INVALID_LOGIN_MSG = 'Invalid username or password.'

def get_login_attempt_state(ip):
    attempts, lock_until = login_attempts.get(ip, [0, None])

    if lock_until and time() >= lock_until:
        login_attempts.pop(ip, None)
        return 0, None

    return attempts, lock_until

def record_failed_login(ip):
    attempts, lock_until = get_login_attempt_state(ip)
    attempts += 1

    if attempts >= MAX_LOGIN_ATTEMPTS:
        lock_until = time() + LOGIN_LOCKOUT_SECONDS

    login_attempts[ip] = [attempts, lock_until]
    return attempts, lock_until

def clear_failed_logins(ip):
    login_attempts.pop(ip, None)

def hash_password(password):
    return password_hasher.hash(password)

def verify_password(stored_password, password):
    if not stored_password:
        return False, False

    if stored_password.startswith('$argon2'):
        try:
            password_hasher.verify(stored_password, password)
        except (InvalidHashError, VerificationError, VerifyMismatchError):
            return False, False

        return True, password_hasher.check_needs_rehash(stored_password)

    if check_password_hash(stored_password, password):
        return True, True

    return False, False

@auth_bp.route('/', methods=['GET', 'POST'])
@limiter.limit('10 per minute')
def home():
    if request.method == 'POST':
        db = get_db()
        cursor = db.cursor()
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''
        confirmed_pswd = request.form.get('confirm_password') or ''
        user_validation = Validate(username)
        pswd_requirements = Validate(password)

        valid = True
        if not user_validation.username_is_valid():
            flash(INVALID_MSG.format('username'))
            valid = False

        if not pswd_requirements.pswd_requirements():
            flash(
                'Password must be at least 8 characters and include uppercase, '
                'lowercase, a number, and a symbol.'
            )
            valid = False

        if password != confirmed_pswd:
            flash('Passwords do not match')
            valid = False

        if valid:
            cursor.execute(
                'SELECT id FROM users WHERE lower(username) = lower(?)',
                (username,)
            )

            user = cursor.fetchone()

            if user:
                flash('Username already exists')
                return render_template('index.html')

            hashed_password = hash_password(password)
            user_id = new_uuid()

            cursor.execute(
                'INSERT INTO users (id, username, password) VALUES (?, ?, ?)',
                (user_id, username, hashed_password),
            )
            db.commit()
            cursor.close()

            return redirect(url_for('auth.login'))

    return render_template('index.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit('10 per minute')
def login():
    ip = get_remote_address()
    attempts, lock_until = get_login_attempt_state(ip)

    if lock_until:
        remaining = int(lock_until - time())

        flash(
            f'Too many failed attempts. Try again in {remaining} seconds.'
        )

        return render_template('login.html')

    if request.method == 'POST':
        db = get_db()
        cursor = db.cursor()
        username = (request.form.get('username') or '').strip()
        password = request.form.get('password') or ''

        if username and password:
            cursor.execute(
                'SELECT id, username, password FROM users WHERE lower(username) = lower(?)',
                (username,),
            )
            result = cursor.fetchone()
            password_valid = False
            needs_rehash = False

            if result:
                user_id = result['id']
                stored_username = result['username']
                stored_password = result['password']
                password_valid, needs_rehash = verify_password(
                    stored_password,
                    password,
                )

            if not result or not password_valid:
                attempts, lock_until = record_failed_login(ip)

                if lock_until:
                    flash('Too many failed attempts. Try again in 5 minutes.')

                else:
                    flash(INVALID_LOGIN_MSG)

                return render_template('login.html')

            if needs_rehash:
                cursor.execute(
                    'UPDATE users SET password = ? WHERE id = ?',
                    (hash_password(password), user_id),
                )
                db.commit()
            
            clear_failed_logins(ip)

            session.clear()
            session.permanent = True
            session['user_id'] = user_id
            session['username'] = stored_username
            return redirect(url_for('dashboard.dashboard'))

        flash(INVALID_LOGIN_MSG)

    return render_template('login.html')

@auth_bp.route('/logout', methods=['POST'])
@limiter.limit('10 per minute')
def logout():
    session.clear()
    return redirect(url_for('auth.home'))