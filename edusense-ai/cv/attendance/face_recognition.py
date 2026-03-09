import cv2
from deepface import DeepFace
import json
import os
import pandas as pd

KNOWN_FACES_DIR = "n:/CV/edusense-ai/cv/attendance/known_faces/"
REGISTERED_DB = "n:/CV/edusense-ai/cv/attendance/students.json"

def load_students():
    """Load student metadata from JSON database."""
    if os.path.exists(REGISTERED_DB):
        with open(REGISTERED_DB) as f:
            return json.load(f)
    return {}

def recognize_face_from_frame(frame) -> dict:
    """
    Takes a webcam frame, detects and identifies faces using DeepFace.
    Returns: { "name": "Riya", "confidence": 0.92, "status": "recognized" }
    """
    try:
        # Save frame temporarily for DeepFace
        temp_path = "n:/CV/edusense-ai/cv/attendance/current_frame.jpg"
        cv2.imwrite(temp_path, frame)

        # Using DeepFace to find matches
        # model_name: "VGG-Face", "Facenet", "Facenet512", "OpenFace", "DeepFace", "DeepID", "ArcFace", "Dlib", "SFace"
        result = DeepFace.find(
            img_path=temp_path,
            db_path=KNOWN_FACES_DIR,
            enforce_detection=True,
            detector_backend="retinaface",
            model_name="Facenet512",
            distance_metric="cosine",
            silent=True
        )

        DISTANCE_THRESHOLD = 0.30

        if result and len(result[0]) > 0:
            top_match = result[0].iloc[0]
            distance = top_match["distance"]
            
            if distance > DISTANCE_THRESHOLD:
                # Poor match, likely false positive
                return {"name": "Unknown", "confidence": 0, "status": "not_recognized_poor_match"}
            
            # Extract name from the file path
            identity_path = top_match["identity"]
            # File name is like "911123205010-dhivagar.jpg" or "Amanullah.jpg"
            filename = os.path.basename(identity_path)
            name = os.path.splitext(filename)[0]
            
            # Confidence roughly mapped (lower distance = higher confidence)
            confidence = 1 - distance
            
            return {
                "name": name,
                "confidence": round(float(confidence), 2),
                "status": "recognized",
                "identity": identity_path
            }
        else:
            return {"name": "Unknown", "confidence": 0, "status": "not_recognized"}

    except Exception as e:
        return {"name": "Unknown", "confidence": 0, "status": "error", "error": str(e)}

if __name__ == "__main__":
    # Test with webcam if run directly
    cap = cv2.VideoCapture(0)
    print("Press 'q' to quit testing.")
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        res = recognize_face_from_frame(frame)
        if res["status"] == "recognized":
            print(f"Recognized: {res['name']} ({res['confidence']})")
            cv2.putText(frame, f"{res['name']} ({res['confidence']})", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "Unknown", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
        cv2.imshow("Test Recognize", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()
