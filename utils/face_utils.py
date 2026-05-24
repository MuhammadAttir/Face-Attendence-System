import face_recognition
import cv2
import numpy as np
import pickle

def get_face_encoding(image_path):
    """
    Loads an image from a path and returns the face encoding.
    Returns None if no face is found.
    """
    try:
        # Load the image using face_recognition
        image = face_recognition.load_image_file(image_path)
        
        # Find all face encodings in the image
        encodings = face_recognition.face_encodings(image)
        
        if len(encodings) > 0:
            # Return the first face encoding found
            return encodings[0]
        return None
    except Exception as e:
        print(f"Error processing image {image_path}: {e}")
        return None

def match_face(unknown_encoding, known_encodings_list, tolerance=0.6):
    """
    Compares an unknown encoding against a list of known encodings.
    Returns a list of boolean matches.
    """
    return face_recognition.compare_faces(known_encodings_list, unknown_encoding, tolerance=tolerance)
