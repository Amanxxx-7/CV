import cv2
from deepface import DeepFace
from datetime import datetime
import os
from collections import defaultdict

# ─── Tuning Parameters ─────────────────────────────────────────────────────────
# For Facenet512 (cosine distance): lower = more similar.
# 0.25 is a very strict threshold to eliminate false positives.
DISTANCE_THRESHOLD = 0.30

# How many consecutive frames must confirm the same person before marking present.
# Higher = fewer false positives but slightly slower response.
CONFIRMATION_FRAMES_REQUIRED = 3

# Minimum face size in pixels — ignore tiny detections (background noise).
MIN_FACE_WIDTH = 100
MIN_FACE_HEIGHT = 100
# ───────────────────────────────────────────────────────────────────────────────

class LiveAttendanceTracker:
    def __init__(self, known_faces_dir: str):
        self.known_faces_dir = known_faces_dir
        self.marked_today = set()
        self.attendance_log = []

        # Counts consecutive detections per name — require N before marking present
        self.pending_confirmations = defaultdict(int)

        # Load OpenCV's built-in face detector (Haar Cascade)
        # This is a fast pre-filter: if OpenCV can't find a face, skip DeepFace entirely
        cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        self.face_cascade = cv2.CascadeClassifier(cascade_path)

    def _opencv_detect_faces(self, frame):
        """
        Quick OpenCV face pre-detection. Returns list of (x, y, w, h) for all
        faces found that meet the minimum size requirement.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=6,          # Higher = fewer false detections
            minSize=(MIN_FACE_WIDTH, MIN_FACE_HEIGHT)
        )
        return faces if len(faces) > 0 else []

    def process_frame(self, frame):
        """
        Process a single frame. Returns a tuple:
        - newly_marked: list of newly confirmed attendance records
        - face_boxes: list of (x, y, w, h) for drawing on screen
        - candidate_name: name being confirmed (or None), for UI display
        """
        newly_marked = []
        candidate_name = None

        # STEP 1: Fast pre-check — does OpenCV even see a face?
        face_boxes = self._opencv_detect_faces(frame)
        if len(face_boxes) == 0:
            # No face detected by OpenCV → reset all pending confirmations
            self.pending_confirmations.clear()
            return newly_marked, [], None

        # STEP 2: A real face exists — run DeepFace recognition
        try:
            results = DeepFace.find(
                img_path=frame,
                db_path=self.known_faces_dir,
                enforce_detection=True,   # Strict detection ensures no fake faces are passed
                detector_backend="retinaface",
                silent=True,
                model_name="Facenet512",
                distance_metric="cosine"
            )

            if results and len(results[0]) > 0:
                top_match = results[0].iloc[0]
                distance = top_match["distance"]

                # STEP 3: Apply strict distance threshold
                if distance > DISTANCE_THRESHOLD:
                    # Match confidence too low — likely a false positive
                    self.pending_confirmations.clear()
                    return newly_marked, face_boxes, None

                name = self._extract_name(top_match["identity"])

                # STEP 4: Require N confirmations before marking present
                if name not in self.marked_today:
                    self.pending_confirmations[name] += 1
                    candidate_name = name
                    count = self.pending_confirmations[name]

                    if count >= CONFIRMATION_FRAMES_REQUIRED:
                        # Confirmed! Mark present.
                        self.marked_today.add(name)
                        self.pending_confirmations.pop(name, None)
                        record = {
                            "name": name,
                            "marked_at": datetime.now().isoformat(),
                            "method": "face_recognition",
                            "distance": round(distance, 3),
                            "confidence": round(1 - distance, 3)
                        }
                        self.attendance_log.append(record)
                        newly_marked.append(record)
                else:
                    # Already marked — just show their name on screen
                    candidate_name = f"{name} ✓"

        except Exception as e:
            pass  # DeepFace can fail on edge cases; silently skip

        return newly_marked, face_boxes, candidate_name

    def _extract_name(self, identity_path: str) -> str:
        filename = os.path.basename(identity_path)
        return os.path.splitext(filename)[0]

    def run(self, duration_seconds=60):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot open webcam.")
            return self.attendance_log

        start_time = datetime.now()
        print(f"📷 Live attendance running for {duration_seconds}s...")
        print(f"   Distance threshold : {DISTANCE_THRESHOLD} (lower = stricter)")
        print(f"   Confirmations req  : {CONFIRMATION_FRAMES_REQUIRED} frames")
        print(f"   Press Q to quit early.\n")

        while (datetime.now() - start_time).total_seconds() < duration_seconds:
            ret, frame = cap.read()
            if not ret:
                break

            newly_marked, face_boxes, candidate_name = self.process_frame(frame)

            # Print confirmed students
            for r in newly_marked:
                print(f"✅ {r['name']} marked PRESENT  (distance={r['distance']}, confidence={r['confidence']})  @ {r['marked_at']}")

            # ── Draw UI on frame ──────────────────────────────────────────────
            elapsed = int((datetime.now() - start_time).total_seconds())
            remaining = max(0, duration_seconds - elapsed)

            # Draw face bounding boxes
            for (x, y, w, h) in face_boxes:
                color = (0, 255, 0) if candidate_name else (0, 165, 255)
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

            # Status text
            status = f"Scanning... {remaining}s left"
            cv2.putText(frame, status, (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

            # Show candidate name being confirmed
            if candidate_name:
                if "✓" in str(candidate_name):
                    label = f"{candidate_name}"
                    label_color = (0, 255, 0)
                else:
                    conf_count = self.pending_confirmations.get(candidate_name, 0)
                    label = f"Confirming: {candidate_name} ({conf_count}/{CONFIRMATION_FRAMES_REQUIRED})"
                    label_color = (0, 200, 255)
                cv2.putText(frame, label, (10, 65),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, label_color, 2)

            # Show already-marked students list
            for i, name in enumerate(sorted(self.marked_today)):
                cv2.putText(frame, f"  {name}", (10, 100 + i * 25),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 128), 1)

            cv2.imshow("EduSense Live Attendance", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                print("Stopped by user.")
                break

        cap.release()
        cv2.destroyAllWindows()

        print(f"\n📊 Attendance Summary: {len(self.attendance_log)} student(s) marked present")
        for r in self.attendance_log:
            print(f"   • {r['name']} @ {r['marked_at']}  (conf={r['confidence']})")

        return self.attendance_log


if __name__ == "__main__":
    KNOWN_DIR = "n:/CV/edusense-ai/cv/attendance/known_faces/"
    tracker = LiveAttendanceTracker(KNOWN_DIR)
    records = tracker.run(duration_seconds=60)
