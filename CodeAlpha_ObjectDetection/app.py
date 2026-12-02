import cv2
from ultralytics import YOLO

# Load the pre-trained YOLO model
print("Loading YOLO model...")
model = YOLO("yolo11n.pt")

# Open the webcam
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Webcam not found!")
    exit()

print("AI Object Detection and Tracking Started")
print("Press Q to quit.")

while True:

    # Read webcam frame
    ret, frame = cap.read()

    if not ret:
        print("Error: Unable to read webcam.")
        break

    # Detect and track objects using YOLO
    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        conf=0.4,
        verbose=False
    )

    # Draw bounding boxes, labels and tracking IDs
    output = results[0].plot()

    # Display output
    cv2.imshow("AI Object Detection and Tracking", output)

    # Press Q to exit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Release webcam and close windows
cap.release()
cv2.destroyAllWindows()

print("Application Closed Successfully")