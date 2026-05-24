from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import login_required
from models import db
from models.user import User
from models.face_encoding import FaceEncoding
import os
import uuid
from werkzeug.utils import secure_filename
from utils.face_utils import get_face_encoding
import pickle

users_bp = Blueprint('users', __name__)

@users_bp.route('/users/register', methods=['GET', 'POST'])
@login_required
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        employee_id = request.form.get('employee_id')
        department = request.form.get('department')
        images = request.files.getlist('images')

        # Validation
        if User.query.filter_by(employee_id=employee_id).first():
            flash('A user with this Employee ID already exists.', 'danger')
            return redirect(url_for('users.register'))

        if not images or len(images) < 5:
            flash('Please upload at least 5 images for better accuracy.', 'warning')
            return redirect(url_for('users.register'))

        # Create user folder
        folder_name = f"{employee_id}_{uuid.uuid4().hex[:8]}"
        user_upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], folder_name)
        os.makedirs(user_upload_path, exist_ok=True)

        new_user = User(
            full_name=full_name,
            employee_id=employee_id,
            department=department,
            image_folder=folder_name
        )
        db.session.add(new_user)
        db.session.flush() # To get the new_user.id

        valid_encodings = 0
        for i, img in enumerate(images):
            if img.filename == '':
                continue
            
            # Secure filename and save
            filename = secure_filename(f"img_{i}_{img.filename}")
            img_path = os.path.join(user_upload_path, filename)
            img.save(img_path)

            # Get encoding
            encoding = get_face_encoding(img_path)
            if encoding is not None:
                # Save encoding to DB
                encoding_bytes = pickle.dumps(encoding)
                face_encoding = FaceEncoding(user_id=new_user.id, encoding_data=encoding_bytes)
                db.session.add(face_encoding)
                valid_encodings += 1
            else:
                # If no face found in this image, we could delete it, but let's keep it for now and log
                print(f"No face found in {filename}")

        if valid_encodings == 0:
            db.session.rollback()
            flash('No faces detected in the uploaded images. Registration failed.', 'danger')
            return redirect(url_for('users.register'))

        db.session.commit()
        flash(f'Successfully registered {full_name} with {valid_encodings} face encodings.', 'success')
        return redirect(url_for('dashboard.index'))

    return render_template('register.html')
