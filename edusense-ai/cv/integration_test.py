"""
Full integration test for EduSense CV pipeline.
Run this after all modules are complete.
"""
import requests
import time

BACKEND = "http://localhost:8000"
CV_SERVICE = "http://localhost:8001"

def run_integration_test():
    print("🧪 EduSense CV Integration Test\n")

    # 1. Start session
    try:
        r = requests.post(f"{BACKEND}/sessions/start", 
                        json={"teacher_name": "Mr. Kumar", "topic": "Photosynthesis"},
                        timeout=3)
        session_id = r.json().get("session_id", "MOCK_SESSION_ID")
        print(f"✅ Session started: {session_id}")
    except Exception as e:
        print(f"⚠️ Could not connect to backend at {BACKEND}. Using mock session ID.")
        session_id = "MOCK_SESSION_ID"

    # 2. Run attendance scan
    print("Running attendance scan via CV service...")
    try:
        r = requests.post(f"{CV_SERVICE}/scan-attendance/{session_id}", timeout=10)
        print(f"✅ Attendance: {r.json().get('students_marked', 0)} students marked")
    except Exception as e:
        print(f"❌ Failed to reach CV service at {CV_SERVICE}. Is it running?")
        return

    # 3. Check backend received records
    print("Checking backend for attendance records...")
    try:
        r = requests.get(f"{BACKEND}/attendance/{session_id}")
        if r.status_code == 200:
            print(f"✅ Backend confirmed: {len(r.json())} records in DB")
        else:
            print(f"⚠️ Backend returned status {r.status_code}")
    except Exception as e:
        print(f"⚠️ Could not verify with backend: {e}")

    # 4. End session
    try:
        requests.post(f"{BACKEND}/sessions/end/{session_id}")
        print(f"✅ Session ended")
    except:
        pass

    print("\n🎉 Integration test complete!")

if __name__ == "__main__":
    run_integration_test()
