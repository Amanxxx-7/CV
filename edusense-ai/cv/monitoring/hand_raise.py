import cv2
import mediapipe as mp
from datetime import datetime

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

def detect_hand_raise(frame, hands_detector) -> dict:
    """
    Detects if a hand is raised in the frame.
    A hand is "raised" if wrist landmark is above shoulder level (y < 0.45 in normalized coords).
    """
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands_detector.process(rgb_frame)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            wrist_y = hand_landmarks.landmark[mp_hands.HandLandmark.WRIST].y
            middle_tip_y = hand_landmarks.landmark[mp_hands.HandLandmark.MIDDLE_FINGER_TIP].y

            # In MediaPipe y increases from top to bottom. 0 is top, 1 is bottom.
            # "Above" means lower y.
            if wrist_y < 0.45 and middle_tip_y < wrist_y:
                return {
                    "hand_raised": True,
                    "confidence": 0.90,
                    "timestamp": datetime.now().isoformat()
                }

    return {"hand_raised": False, "confidence": 1.0}


def run_hand_raise_monitor():
    """Live webcam hand raise monitor — press Q to quit."""
    cap = cv2.VideoCapture(0)
    # Using 'with' is better for MediaPipe detector resource management
    with mp_hands.Hands(min_detection_confidence=0.7, min_tracking_confidence=0.5) as hands:

        print("🖐 Hand Raise Monitor Active — Press Q to quit")
        hand_raise_log = []

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            result = detect_hand_raise(frame, hands)
            if result["hand_raised"]:
                print(f"🖐 Hand Raised detected at {result['timestamp']}")
                hand_raise_log.append(result)

            cv2.putText(frame,
                "HAND RAISED!" if result["hand_raised"] else "Monitoring...",
                (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1,
                (0, 255, 0) if result["hand_raised"] else (0, 0, 255), 2)

            cv2.imshow("EduSense — Hand Raise Monitor", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    return hand_raise_log

if __name__ == "__main__":
    run_hand_raise_monitor()
