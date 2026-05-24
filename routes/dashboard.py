from flask import Blueprint, render_template
from flask_login import login_required
from models.user import User
from models.attendance import Attendance
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    total_users = User.query.count()
    today = datetime.utcnow().date()
    today_attendance = Attendance.query.filter_by(date=today).count()
    
    recent_logs = Attendance.query.order_by(Attendance.date.desc(), Attendance.time.desc()).limit(10).all()
    
    return render_template('dashboard.html', 
                           total_users=total_users, 
                           today_attendance=today_attendance,
                           recent_logs=recent_logs)
