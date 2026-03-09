import cv2
import numpy as np
import face_recognition
import os
from datetime import datetime

# --- Global Variables & Setup ---
# Path to the directory where registered faces are stored
path = 'images'
# Create the directories if they don't exist
if not os.path.exists(path):
    os.makedirs(path)
if not os.path.exists('attendance_reports'):
    os.makedirs('attendance_reports')

# --- Function to Register a New Face ---
def register_face():
    """Captures a user's face and saves it with their Reg No and Name."""
    # MODIFIED: Ask for both registration number and name
    reg_no = input("Please enter your registration number: ")
    name = input("Please enter your name: ")

    # MODIFIED: Validate both inputs
    if not reg_no.strip() or not name.strip():
        print("Registration number and name cannot be empty.")
        return

    print("\nStarting webcam for registration...")
    print("Position your face in the center and press 's' to save the image.")
    print("Press 'q' to quit without saving.")
    
    cap = cv2.VideoCapture(0)
    
    while True:
        success, img = cap.read()
        if not success:
            print("Failed to capture image from webcam.")
            break

        cv2.putText(img, "Press 's' to save, 'q' to quit", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        cv2.imshow('Register Face', img)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            # MODIFIED: Create a filename with both Reg No and Name
            filename = f"{reg_no}-{name}.jpg"
            image_path = os.path.join(path, filename)
            cv2.imwrite(image_path, img)
            print(f"✅ Image saved successfully for {reg_no} - {name}!")
            break
        
        if key == ord('q'):
            print("Registration cancelled.")
            break

    cap.release()
    cv2.destroyAllWindows()


# --- Function to Mark Attendance ---
# NO CHANGES NEEDED HERE. It automatically adapts to the new filename format.
def mark_attendance():
    """Loads registered faces, recognizes them, and marks attendance."""
    print("\nStarting attendance system...")

    # 1. Load registered images and create encodings
    images = []
    classNames = []
    myList = os.listdir(path)

    if not myList:
        print("⚠️ No faces have been registered yet. Please register a face first.")
        return

    print("Loading known faces...")
    for cl in myList:
        curImg = cv2.imread(f'{path}/{cl}')
        images.append(curImg)
        # This now correctly extracts "RegNo-Name" from the filename
        classNames.append(os.path.splitext(cl)[0])
    
    print(f"Known faces: {classNames}")

    def findEncodings(images_list):
        encodeList = []
        for img in images_list:
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            try:
                encode = face_recognition.face_encodings(img_rgb)[0]
                encodeList.append(encode)
            except IndexError:
                print(f"Warning: No face found in an image. Skipping.")
        return encodeList

    encodeListKnown = findEncodings(images)
    print("✅ Encoding complete. Starting webcam...")
    print("Press 'q' to stop the attendance process.")

    # 2. Function to write attendance to CSV
    def log_attendance(name):
        today_date_str = datetime.now().strftime('%Y-%m-%d')
        file_path = f'attendance_reports/Attendance_{today_date_str}.csv'
        with open(file_path, 'a+') as f:
            f.seek(0)
            myDataList = f.readlines()
            nameList = [line.split(',')[0] for line in myDataList]
            if name not in nameList:
                now = datetime.now()
                dtString = now.strftime('%H:%M:%S')
                f.writelines(f'\n{name},{dtString}')
                print(f"Attendance marked for {name}")

    # 3. Start webcam for real-time recognition
    cap = cv2.VideoCapture(0)
    while True:
        success, img = cap.read()
        if not success:
            break

        imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
        imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

        facesCurFrame = face_recognition.face_locations(imgS)
        encodesCurFrame = face_recognition.face_encodings(imgS, facesCurFrame)

        for encodeFace, faceLoc in zip(encodesCurFrame, facesCurFrame):
            matches = face_recognition.compare_faces(encodeListKnown, encodeFace)
            faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)
            matchIndex = np.argmin(faceDis)

            name = "UNKNOWN"
            if matches[matchIndex]:
                name = classNames[matchIndex].upper()
                log_attendance(name)

            y1, x2, y2, x1 = [v * 4 for v in faceLoc]
            color = (0, 255, 0) if name != "UNKNOWN" else (0, 0, 255)
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 2)
            cv2.rectangle(img, (x1, y2 - 35), (x2, y2), color, cv2.FILLED)
            cv2.putText(img, name, (x1 + 6, y2 - 6), cv2.FONT_HERSHEY_COMPLEX, 0.8, (255, 255, 255), 2)
        
        cv2.imshow('Attendance System', img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()


# --- Main Menu ---
def main():
    """Displays the main menu and runs the selected function."""
    while True:
        print("\n--- Face Recognition Attendance System ---")
        print("1. Register a New Face")
        print("2. Mark Attendance")
        print("3. Exit")
        choice = input("Enter your choice (1/2/3): ")

        if choice == '1':
            register_face()
        elif choice == '2':
            mark_attendance()
        elif choice == '3':
           print("Exiting program. Goodbye!")
           break
        else:
            print("Invalid choice. Please enter 1, 2, or 3.")

if __name__ == "__main__":
    main()