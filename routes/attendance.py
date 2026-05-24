from flask import Blueprint, render_template, Response, request, current_app
from flask_login import login_required

from models import db
from models.user import User
from models.attendance import Attendance

from utils.camera import VideoCamera

from datetime import datetime
import csv
from io import StringIO

attendance_bp = Blueprint('attendance', __name__)

camera = None


# -------------------------
# LIVE PAGE
# -------------------------
@attendance_bp.route('/attendance/live')
@login_required
def live():
    return render_template('attendance.html')


# -------------------------
# STREAM GENERATOR
# -------------------------
def gen(camera_instance):
    while True:
        frame = camera_instance.get_frame()

        if frame is not None:
            yield (
                b'--frame\r\n'
                b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n\r\n'
            )


# -------------------------
# VIDEO FEED ROUTE
# -------------------------
@attendance_bp.route('/video_feed')
@login_required
def video_feed():
    global camera

    if camera is None:
        # IMPORTANT FIX: pass Flask app instance
        camera = VideoCamera(current_app._get_current_object())

    return Response(
        gen(camera),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


# -------------------------
# HISTORY PAGE
# -------------------------
@attendance_bp.route('/attendance/history')
@login_required
def history():

    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    date_filter = request.args.get('date', '')

    query = Attendance.query.join(User)

    if search:
        query = query.filter(
            (User.full_name.contains(search)) |
            (User.employee_id.contains(search))
        )

    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter(Attendance.date == filter_date)
        except ValueError:
            pass

    pagination = query.order_by(
        Attendance.date.desc(),
        Attendance.time.desc()
    ).paginate(page=page, per_page=15)

    return render_template(
        'history.html',
        pagination=pagination,
        search=search,
        date_filter=date_filter
    )


# -------------------------
# EXPORT CSV
# -------------------------
@attendance_bp.route('/attendance/export')
@login_required
def export_csv():

    date_filter = request.args.get('date', '')

    query = Attendance.query.join(User).order_by(
        Attendance.date.desc(),
        Attendance.time.desc()
    )

    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            query = query.filter(Attendance.date == filter_date)
        except ValueError:
            pass

    records = query.all()

    def generate():
        data = StringIO()
        writer = csv.writer(data)

        # header
        writer.writerow([
            'ID',
            'Full Name',
            'Employee ID',
            'Department',
            'Date',
            'Time',
            'Status'
        ])

        yield data.getvalue()
        data.seek(0)
        data.truncate(0)

        # rows
        for record in records:
            writer.writerow([
                record.id,
                record.user.full_name,
                record.user.employee_id,
                record.user.department,
                record.date.strftime('%Y-%m-%d'),
                record.time.strftime('%H:%M:%S'),
                record.status
            ])

            yield data.getvalue()
            data.seek(0)
            data.truncate(0)

    filename = f"attendance_{date_filter if date_filter else 'all'}.csv"

    return Response(
        generate(),
        mimetype='text/csv',
        headers={
            "Content-Disposition": f"attachment; filename={filename}"
        }
    )