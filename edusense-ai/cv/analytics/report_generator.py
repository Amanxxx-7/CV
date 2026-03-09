from datetime import datetime

def generate_session_report(
    session_id: str,
    attendance_records: list,
    engagement_summary: dict,
    activity_log: list,
    questions_asked: int = 0
) -> dict:
    """
    Generates a complete post-session analytics report.
    """
    present_count = len(attendance_records)
    # total_students could be passed in or loaded from a master DB
    total_students = 30 # Mock total
    
    hand_raises = sum(1 for e in activity_log if e["event_type"] == "hand_raised")
    distractions = sum(1 for e in activity_log if e["event_type"] == "student_distracted")

    report = {
        "session_id": session_id,
        "generated_at": datetime.now().isoformat(),
        "attendance": {
            "present": present_count,
            "total": total_students,
            "percentage": round((present_count / total_students * 100) if total_students else 0, 1)
        },
        "engagement": {
            "average_score": engagement_summary.get("session_avg_engagement", 0),
            "peak": engagement_summary.get("peak_engagement", 0),
            "low_moments": engagement_summary.get("low_engagement_moments", 0)
        },
        "participation": {
            "hand_raises": hand_raises,
            "questions_asked": questions_asked,
            "distraction_events": distractions
        },
        "recommendations": _generate_recommendations(engagement_summary, distractions)
    }
    return report

def _generate_recommendations(engagement: dict, distractions: int) -> list:
    recs = []
    avg = engagement.get("session_avg_engagement", 100)
    if avg < 60:
        recs.append("Consider more interactive activities — engagement dropped below 60%")
    if distractions > 5:
        recs.append("Multiple distraction events detected — check seating arrangement")
    if avg > 85:
        recs.append("Excellent session! Students were highly engaged throughout.")
    
    return recs if recs else ["Session went well — no significant issues detected."]

if __name__ == "__main__":
    # Test report generation
    mock_attendance = [{"name": "Student A"}, {"name": "Student B"}]
    mock_engagement = {"session_avg_engagement": 75.5, "peak_engagement": 0.95, "low_engagement_moments": 2}
    mock_activity = [{"event_type": "hand_raised"}, {"event_type": "hand_raised"}]
    
    report = generate_session_report("SESS123", mock_attendance, mock_engagement, mock_activity)
    import json
    print(json.dumps(report, indent=2))
