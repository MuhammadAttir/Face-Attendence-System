import cv2
import face_recognition
import numpy as np
import pickle
from datetime import datetime

from models import db
from models.face_encoding import FaceEncoding
from models.attendance import Attendance


class VideoCamera:
    def __init__(self, app):
        self.app = app

        # Camera setup
        self.video = cv2.VideoCapture(0)
        self.video.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.video.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Face data
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_user_ids = []

        # Performance control
        self.frame_count = 0
        self.current_faces = []
        self.current_locations = []

        self.load_encodings()

    def __del__(self):
        self.video.release()

    # ---------------------------
    # LOAD FACES FROM DATABASE
    # ---------------------------
    def load_encodings(self):
        with self.app.app_context():
            encodings = FaceEncoding.query.all()

            for enc in encodings:
                try:
                    encoding_arr = pickle.loads(enc.encoding_data)
                    self.known_face_encodings.append(encoding_arr)
                    self.known_face_names.append(enc.user.full_name)
                    self.known_user_ids.append(enc.user_id)
                except Exception as e:
                    print("Encoding load error:", e)

    # ---------------------------
    # MARK ATTENDANCE
    # ---------------------------
    def mark_attendance(self, user_id):
        with self.app.app_context():
            try:
                today = datetime.utcnow().date()

                existing = Attendance.query.filter_by(
                    user_id=user_id,
                    date=today
                ).first()

                if not existing:
                    attendance = Attendance(
                        user_id=user_id,
                        date=today,
                        time=datetime.utcnow().time()
                    )

                    db.session.add(attendance)
                    db.session.commit()

                    print(f"Attendance marked for user {user_id}")
                    return True

                return False

            except Exception as e:
                print("Attendance error:", e)
                db.session.rollback()
                return False

    # ---------------------------
    # GET FRAME FOR STREAMING
    # ---------------------------
    def get_frame(self):

        success, image = self.video.read()
        if not success:
            return None

        # Flip camera (mirror view)
        image = cv2.flip(image, 1)

        # Process every 3rd frame (faster)
        self.frame_count += 1

        if self.frame_count % 3 == 0:

            small_frame = cv2.resize(image, (0, 0), fx=0.25, fy=0.25)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)

            face_locations = face_recognition.face_locations(
                rgb_small_frame,
                model="hog"
            )

            face_encodings = face_recognition.face_encodings(
                rgb_small_frame,
                face_locations
            )

            self.current_faces = []
            self.current_locations = face_locations

            for face_encoding in face_encodings:

                name = "Unknown"

                if len(self.known_face_encodings) > 0:

                    matches = face_recognition.compare_faces(
                        self.known_face_encodings,
                        face_encoding,
                        tolerance=0.5
                    )

                    face_distances = face_recognition.face_distance(
                        self.known_face_encodings,
                        face_encoding
                    )

                    best_match_index = np.argmin(face_distances)

                    if matches[best_match_index]:
                        name = self.known_face_names[best_match_index]
                        user_id = self.known_user_ids[best_match_index]

                        self.mark_attendance(user_id)

                self.current_faces.append(name)

        # Draw boxes
        for (top, right, bottom, left), name in zip(
            self.current_locations,
            self.current_faces
        ):
            top *= 4
            right *= 4
            bottom *= 4
            left *= 4

            color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)

            cv2.rectangle(image, (left, top), (right, bottom), color, 2)
            cv2.rectangle(image, (left, bottom - 35), (right, bottom), color, cv2.FILLED)

            cv2.putText(
                image,
                name,
                (left + 6, bottom - 6),
                cv2.FONT_HERSHEY_DUPLEX,
                0.7,
                (255, 255, 255),
                1
            )

        ret, jpeg = cv2.imencode('.jpg', image)

        if not ret:
            return None

        return jpeg.tobytes()