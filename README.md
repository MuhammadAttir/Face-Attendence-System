# Face Attendance Management System

A full-stack, real-world Face Attendance Management Web Application built with Python, Flask, SQLite, OpenCV, and the `face_recognition` library.

## Features

- **Authentication System**: Secure session-based admin login with bcrypt password hashing.
- **Admin Dashboard**: Real-time statistics of total registered users, today's attendance, and quick actions.
- **Face Registration**: Register users with their details and automatically extract face encodings from uploaded images.
- **Live Camera Attendance**: Real-time webcam streaming with OpenCV to detect and recognize faces and automatically mark attendance.
- **Attendance History**: View, search, and filter attendance logs with pagination.
- **CSV Export**: Export attendance records to CSV files.
- **Modern UI**: Clean, responsive, and professional UI built with Bootstrap 5 and custom CSS.

## Tech Stack

- **Backend**: Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Bcrypt
- **Database**: SQLite (SQLAlchemy ORM)
- **Computer Vision**: OpenCV (`cv2`), `face_recognition`, `dlib`
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5

## Prerequisites

- **Python 3.8+**
- **CMake** and **Visual Studio C++ Build Tools** (Required on Windows for `dlib` installation).

## Installation & Setup

1. **Clone or Download the Repository**

2. **Navigate to the Project Directory**
   ```bash
   cd face_attendance_system
   ```

3. **Create a Virtual Environment (Recommended)**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

4. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the Application**
   ```bash
   python app.py
   ```
   *The database (`database.db`) and default admin user will be created automatically on the first run.*

6. **Access the App**
   Open your browser and navigate to `http://127.0.0.1:5000`

## Default Admin Credentials

- **Username**: `admin`
- **Password**: `admin`

> **Note:** Please change these credentials or add a feature to update them in a production environment.

## Project Structure

```
face_attendance_system/
│
├── app.py                  # Main application factory
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
├── database.db             # SQLite database (auto-generated)
├── static/
│   ├── css/style.css       # Custom styles
│   └── uploads/            # Registered user face images
├── templates/              # HTML templates (Bootstrap)
│   ├── base.html
│   ├── login.html
│   ├── dashboard.html
│   ├── register.html
│   ├── attendance.html
│   └── history.html
├── models/                 # SQLAlchemy DB Models
│   ├── __init__.py
│   ├── admin.py
│   ├── user.py
│   ├── face_encoding.py
│   └── attendance.py
├── routes/                 # Flask Blueprints
│   ├── __init__.py
│   ├── auth.py
│   ├── dashboard.py
│   ├── users.py
│   └── attendance.py
└── utils/                  # Helper modules
    ├── __init__.py
    ├── camera.py           # OpenCV Video Capture
    └── face_utils.py       # face_recognition wrapper
```

## Important Notes

- **Webcam Access**: The webcam is accessed server-side using OpenCV (`cv2.VideoCapture(0)`). This is designed to run locally where the server and the browser are on the same machine.
- **Accuracy**: For best results, ensure good lighting and clear face visibility when registering new users (minimum 5 images recommended).
