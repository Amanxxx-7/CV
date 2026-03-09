from datetime import datetime
import json
import requests

class ClassroomActivityLogger:
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.events = []

    def log(self, event_type: str, details: dict = {}):
        """
        event_type options: "hand_raised", "student_distracted",
        "engagement_drop", "teacher_board_usage", "student_entered"
        """
        event = {
            "id": len(self.events) + 1,
            "session_id": self.session_id,
            "event_type": event_type,
            "timestamp": datetime.now().isoformat(),
            "details": details
        }
        self.events.append(event)
        print(f"LOG [{event_type}]: {details}")
        return event

    def get_timeline(self) -> list:
        return self.events

    def save_to_file(self, path: str):
        with open(path, 'w') as f:
            json.dump(self.events, f, indent=2)

    def push_to_backend(self, backend_url: str):
        success_count = 0
        for event in self.events:
            try:
                r = requests.post(f"{backend_url}/sessions/{self.session_id}/log-event", json=event, timeout=2)
                if r.status_code == 200:
                    success_count += 1
            except Exception as e:
                print(f"Failed to push event: {e}")
        return success_count
