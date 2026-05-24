from models import db
from datetime import datetime

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=True)
    image_folder = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    encodings = db.relationship('FaceEncoding', backref='user', cascade='all, delete-orphan')
    attendances = db.relationship('Attendance', backref='user', cascade='all, delete-orphan')
