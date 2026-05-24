import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super-secret-key-change-in-production'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'database.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload folder paths
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
    ENCODINGS_FOLDER = os.path.join(BASE_DIR, 'encodings')
    
    # Create directories if they don't exist
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    os.makedirs(ENCODINGS_FOLDER, exist_ok=True)
