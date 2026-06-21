import os
import face_recognition
import cv2
import pickle

# ✅ Import attendance function
from attendance import mark_attendance

# ✅ Absolute path setup
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENCODING_PATH = os.path.join(BASE_DIR, "data", "gril_team_face_encodings.pkl")

# ✅ Load encodings
with open(ENCODING_PATH, "rb") as f:
    data = pickle.load(f)

# ✅ Start webcam
video_capture = cv2.VideoCapture(0)

# ✅ Track already marked people
marked_names = set()

status_message = ""

while True:
    ret, frame = video_capture.read()

    if not ret:
        print("Failed to grab frame")
        break

    # Convert to RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Detect faces
    boxes = face_recognition.face_locations(rgb)
    encodings = face_recognition.face_encodings(rgb, boxes)

    names = []
    confidences = []

    for encoding in encodings:
        matches = face_recognition.compare_faces(data["encodings"], encoding)
        face_distances = face_recognition.face_distance(data["encodings"], encoding)

        name = "Unknown"
        confidence = 0

        if len(face_distances) > 0:
            best_match_index = face_distances.argmin()

            if matches[best_match_index]:
                name = data["names"][best_match_index]
                confidence = (1 - face_distances[best_match_index]) * 100

                # ✅ Mark attendance only once per session
                if name not in marked_names:
                    mark_attendance(name)
                    marked_names.add(name)

        names.append(name)
        confidences.append(confidence)

    # Draw results
    for ((top, right, bottom, left), name, confidence) in zip(boxes, names, confidences):
        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

        label = f"{name} ({confidence:.2f}%)" if name != "Unknown" else name

        cv2.putText(frame, label, (left, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 255, 0), 2)

    cv2.imshow("Face Recognition", frame)

    # Press 'q' to exit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

video_capture.release()
cv2.destroyAllWindows()