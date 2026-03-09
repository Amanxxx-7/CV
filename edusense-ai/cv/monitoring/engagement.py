import cv2
import mediapipe as mp
from datetime import datetime

mp_face_mesh = mp.solutions.face_mesh

def calculate_engagement_score(face_landmarks) -> float:
    """
    Estimate engagement by checking:
    - Eyes open (Simple check of vertical distance between eye landmarks)
    - Head facing forward (nose tip position relative to face boundaries)
    Returns score 0.0 - 1.0
    """
    # Nose tip landmark index 1
    nose_x = face_landmarks.landmark[1].x
    nose_y = face_landmarks.landmark[1].y

    # Centered face = engaged (roughly 0.35–0.65 range in normalized coordinates)
    facing_forward = 0.35 < nose_x < 0.65 and 0.3 < nose_y < 0.7

    # Eye openness: landmark 159 (upper) vs 145 (lower) for left eye
    # These are normalized coordinates [0, 1]
    eye_distance = abs(face_landmarks.landmark[159].y - face_landmarks.landmark[145].y)
    eye_open = eye_distance > 0.012  # Threshold for "open"

    if facing_forward and eye_open:
        return 1.0
    elif facing_forward or eye_open:
        return 0.6
    else:
        return 0.2


class EngagementMonitor:
    def __init__(self):
        self.scores = []
        self.face_mesh = mp_face_mesh.FaceMesh(
            max_num_faces=30,
            min_detection_confidence=0.5
        )

    def process_frame(self, frame) -> dict:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb)

        if not results.multi_face_landmarks:
            return {"faces_detected": 0, "avg_engagement": 0.0}

        scores = [calculate_engagement_score(fl) for fl in results.multi_face_landmarks]
        avg = sum(scores) / len(scores)

        record = {
            "timestamp": datetime.now().isoformat(),
            "faces_detected": len(scores),
            "avg_engagement": round(avg, 2),
            "individual_scores": scores
        }
        self.scores.append(record)
        return record

    def get_session_summary(self) -> dict:
        if not self.scores:
            return {"avg_engagement": 0, "session_avg_engagement": 0.0}
        
        avg = sum(r["avg_engagement"] for r in self.scores) / len(self.scores)
        return {
            "session_avg_engagement": round(avg * 100, 1),
            "total_readings": len(self.scores),
            "peak_engagement": max(r["avg_engagement"] for r in self.scores) if self.scores else 0,
            "low_engagement_moments": sum(1 for r in self.scores if r["avg_engagement"] < 0.4)
        }

if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    monitor = EngagementMonitor()
    print("Press 'q' to quit engagement monitoring.")
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break
            
        res = monitor.process_frame(frame)
        cv2.putText(frame, f"Faces: {res['faces_detected']} | Engagement: {int(res['avg_engagement']*100)}%", 
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        cv2.imshow("Engagement Monitor", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()
    print(f"Session Summary: {monitor.get_session_summary()}")
