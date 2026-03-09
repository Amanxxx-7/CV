from fastapi import APIRouter, FastAPI
import requests
from attendance.mock_attendance_demo import run_mock_attendance_scan
from datetime import datetime

app = FastAPI(title="EduSense CV API")
router = APIRouter()
BACKEND_URL = "http://localhost:8000"

@router.post("/scan-attendance/{session_id}")
def scan_and_post_attendance(session_id: str):
    """
    Runs attendance scan and pushes results to main backend.
    """
    records = run_mock_attendance_scan()

    # POST each record to Member 3's attendance endpoint
    sent_count = 0
    for record in records:
        try:
            requests.post(f"{BACKEND_URL}/attendance/mark", json={
                "session_id": session_id,
                "student_name": record["student_name"],
                "present": record["present"],
                "marked_at": record["marked_at"],
                "confidence": record["confidence"]
            }, timeout=2)
            sent_count += 1
        except Exception as e:
            print(f"Error posting record for {record['student_name']}: {e}")

    return {
        "session_id": session_id,
        "students_marked": len(records),
        "students_pushed": sent_count,
        "timestamp": datetime.now().isoformat(),
        "status": "attendance_pushed_to_backend" if sent_count > 0 else "failed_or_mock_only"
    }

@router.get("/hand-raises/{session_id}")
def get_hand_raises(session_id: str):
    # Return logged hand raises for this session
    return {"session_id": session_id, "hand_raises": []}  # Phase 2 stub

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
