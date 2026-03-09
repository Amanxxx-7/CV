import time
from datetime import datetime

# Simulated student database
MOCK_STUDENTS = [
    {"id": 1, "name": "Riya Sharma", "roll": "CS001"},
    {"id": 2, "name": "Arjun Patel", "roll": "CS002"},
    {"id": 3, "name": "Priya Nair", "roll": "CS003"},
]

def run_mock_attendance_scan():
    """
    Simulates camera scanning 3 students entering class.
    Returns attendance records.
    """
    print("📷 EduSense Attendance Scanner Starting...")
    attendance_records = []

    for student in MOCK_STUDENTS:
        time.sleep(1)  # Simulate scan time
        record = {
            "student_id": student["id"],
            "student_name": student["name"],
            "roll_number": student["roll"],
            "present": True,
            "marked_at": datetime.now().isoformat(),
            "method": "face_recognition",
            "confidence": 0.94
        }
        attendance_records.append(record)
        print(f"✅ {student['name']} ({student['roll']}) — Present [{record['marked_at']}]")

    print(f"\n📊 Attendance Complete: {len(attendance_records)}/3 students marked")
    return attendance_records

if __name__ == "__main__":
    records = run_mock_attendance_scan()
