import cv2
import os

KNOWN_FACES_DIR = "n:/CV/edusense-ai/cv/attendance/known_faces/"

def register_student():
    """Captures a user's face and saves it with their Reg No and Name."""
    if not os.path.exists(KNOWN_FACES_DIR):
        os.makedirs(KNOWN_FACES_DIR)

    reg_no = input("Please enter your registration number: ")
    name = input("Please enter your name: ")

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
        cv2.imshow('Register Student Face', img)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            filename = f"{reg_no}-{name}.jpg"
            image_path = os.path.join(KNOWN_FACES_DIR, filename)
            cv2.imwrite(image_path, img)
            print(f"✅ Image saved successfully for {reg_no} - {name}!")
            break
        
        if key == ord('q'):
            print("Registration cancelled.")
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    register_student()
