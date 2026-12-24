from ultralytics import YOLO
import cv2
import serial
import time

# -----------------------------
# Load your trained YOLO model
# -----------------------------
model = YOLO("runs/detect/train-4/weights/best.pt")

# -----------------------------
# Connect to Arduino
# Replace COM3 with your port
# -----------------------------
arduino = serial.Serial("COM6", 9600)

# Wait for Arduino connection
time.sleep(2)

# -----------------------------
# Open Laptop Camera
# -----------------------------
cap = cv2.VideoCapture(0)

print("System Started...")
print("Waiting for screw detection from IR sensor...\n")


while True:

    # Check whether Arduino sent any data
    if arduino.in_waiting > 0:

        message = arduino.readline().decode().strip()

        print("Arduino :", message)

        # Run the model only if object is detected
        if message == "OBJECT":

            print("\nObject Detected!")
            print("Capturing Image...\n")

            ret, frame = cap.read()

            if not ret:
                print("Failed to capture image.")
                continue

            # Run YOLO detection

            results = model(frame, conf=0.15, iou=0.5)

            # Draw bounding boxes
            annotated_frame = results[0].plot()

            # Display output
            cv2.imshow("YOLO Detection", annotated_frame)
            cv2.waitKey(1)

            # Variable to check whether anything was detected
            detected = False

            # Check all detected objects
            for box in results[0].boxes:

                class_id = int(box.cls[0])

                print("Class ID :", class_id)

                # ----------------------------------------------------
                # CHANGE THESE VALUES ACCORDING TO YOUR DATASET
                # Example:
                #
                # Good Screw Class = 0
                #
                # OR
                #
                # Defective Classes = 0,1,3,4
                # Good Screw Class = 2
                #
                # Modify below accordingly.
                # ----------------------------------------------------

                # GOOD SCREW
                if class_id == 2:

                    print("GOOD SCREW DETECTED")

                    arduino.write(b'G')

                    detected = True
                    break

                # DEFECTIVE SCREW
                elif class_id in [0, 1, 3, 4]:

                    print("DEFECTIVE SCREW DETECTED")

                    arduino.write(b'D')

                    detected = True
                    break


            # If nothing is detected
            if not detected:

                print("No Screw Detected.\n")

    # Press q to exit the program
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


# -----------------------------
# Release all resources
# -----------------------------
cap.release()
arduino.close()
cv2.destroyAllWindows()