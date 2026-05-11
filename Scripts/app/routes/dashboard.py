from flask import Blueprint, redirect, render_template, session, url_for

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
def dashboard():
    username = session.get('username')

    if not username:
        return redirect(url_for('auth.home'))

    return render_template('dashboard.html', username=username)