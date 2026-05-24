import os
from flask import Flask
from config import Config
from models import db, bcrypt, login_manager

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize Extensions
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    with app.app_context():
        # Register Blueprints
        from routes.auth import auth_bp
        from routes.dashboard import dashboard_bp
        from routes.users import users_bp
        from routes.attendance import attendance_bp

        app.register_blueprint(auth_bp)
        app.register_blueprint(dashboard_bp)
        app.register_blueprint(users_bp)
        app.register_blueprint(attendance_bp)

        # Create Database Tables
        db.create_all()
        
        # Create default admin if not exists
        from models.admin import Admin
        if not Admin.query.filter_by(username='admin').first():
            hashed_pw = bcrypt.generate_password_hash('admin').decode('utf-8')
            admin = Admin(username='admin', password_hash=hashed_pw)
            db.session.add(admin)
            db.session.commit()
            print("Default admin created (admin/admin).")

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
