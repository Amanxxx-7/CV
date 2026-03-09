import sys
import os

# Import the existing modules
from register_students import register_student
from live_attendance import LiveAttendanceTracker

# Correct known directory path
KNOWN_DIR = "n:/CV/edusense-ai/cv/attendance/known_faces/"

def main():
    """Displays the main menu and runs the selected function."""
    while True:
        print("\n" + "="*40)
        print("  EDU-SENSE FACE RECOGNITION SYSTEM  ")
        print("="*40)
        print("1. Register a New Student")
        print("2. Mark Attendance (Live Camera)")
        print("3. Exit")
        print("-"*40)
        
        choice = input("Enter your choice (1, 2, or 3): ").strip()

        if choice == '1':
            print("\n--- Registering New Student ---")
            register_student()
            
        elif choice == '2':
            print("\n--- Marking Attendance ---")
            try:
                duration = int(input("How many seconds to run the camera? (Default 60): ") or 60)
            except ValueError:
                duration = 60
                
            tracker = LiveAttendanceTracker(KNOWN_DIR)
            records = tracker.run(duration_seconds=duration)
            
            print(f"\n✅ Session Complete! {len(records)} students were marked present.")
            
        elif choice == '3':
            print("\nExiting program. Goodbye!")
            sys.exit(0)
            
        else:
            print("\n❌ Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()
