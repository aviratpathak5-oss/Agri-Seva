import cv2
import mediapipe as mp
import math

# ==========================================
# MEDIAPIPE FACE MESH
# ==========================================
mp_face_mesh = mp.solutions.face_mesh
mp_drawing = mp.solutions.drawing_utils

face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# ==========================================
# MOUTH LANDMARKS
# ==========================================
# Upper/lower lip center
UPPER_LIP = 13
LOWER_LIP = 14

# Mouth left/right corners
LEFT_MOUTH = 61
RIGHT_MOUTH = 291

# ==========================================
# MAR FUNCTION
# ==========================================
def calculate_mouth_ratio(landmarks, frame_width, frame_height):

    upper = landmarks[UPPER_LIP]
    lower = landmarks[LOWER_LIP]
    left = landmarks[LEFT_MOUTH]
    right = landmarks[RIGHT_MOUTH]

    upper_point = (
        int(upper.x * frame_width),
        int(upper.y * frame_height)
    )

    lower_point = (
        int(lower.x * frame_width),
        int(lower.y * frame_height)
    )

    left_point = (
        int(left.x * frame_width),
        int(left.y * frame_height)
    )

    right_point = (
        int(right.x * frame_width),
        int(right.y * frame_height)
    )

    # Vertical mouth distance
    vertical_distance = math.dist(
        upper_point,
        lower_point
    )

    # Horizontal mouth distance
    horizontal_distance = math.dist(
        left_point,
        right_point
    )

    if horizontal_distance == 0:
        return 0, upper_point, lower_point, left_point, right_point

    mar = vertical_distance / horizontal_distance

    return (
        mar,
        upper_point,
        lower_point,
        left_point,
        right_point
    )


# ==========================================
# WEBCAM
# ==========================================
cap = cv2.VideoCapture(0)

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Threshold
OPEN_THRESHOLD = 0.35

while True:

    ret, frame = cap.read()

    if not ret:
        break

    # Mirror image
    frame = cv2.flip(frame, 1)

    height, width, _ = frame.shape

    # BGR -> RGB
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    results = face_mesh.process(rgb)

    mouth_status = "NO FACE"
    mar = 0

    if results.multi_face_landmarks:

        face_landmarks = results.multi_face_landmarks[0]

        landmarks = face_landmarks.landmark

        # Calculate MAR
        mar, upper, lower, left, right = calculate_mouth_ratio(
            landmarks,
            width,
            height
        )

        # ==========================================
        # MOUTH OPEN / CLOSE
        # ==========================================
        if mar > OPEN_THRESHOLD:
            mouth_status = "MOUTH OPEN"
        else:
            mouth_status = "MOUTH CLOSED"

        # ==========================================
        # DRAW MOUTH POINTS
        # ==========================================
        cv2.circle(frame, upper, 5, (255, 0, 0), -1)
        cv2.circle(frame, lower, 5, (255, 0, 0), -1)
        cv2.circle(frame, left, 5, (0, 255, 0), -1)
        cv2.circle(frame, right, 5, (0, 255, 0), -1)

        # Draw mouth rectangle/line
        cv2.line(
            frame,
            left,
            right,
            (0, 255, 0),
            2
        )

        cv2.line(
            frame,
            upper,
            lower,
            (255, 0, 0),
            2
        )

        # Draw face mesh
        mp_drawing.draw_landmarks(
            frame,
            face_landmarks,
            mp_face_mesh.FACEMESH_CONTOURS
        )

    # ==========================================
    # DISPLAY STATUS
    # ==========================================
    cv2.putText(
        frame,
        mouth_status,
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.0,
        (0, 255, 0) if mouth_status == "MOUTH OPEN"
        else (0, 0, 255),
        3
    )

    cv2.putText(
        frame,
        f"MAR: {mar:.2f}",
        (20, 90),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2
    )

    cv2.putText(
        frame,
        "Press Q to quit",
        (20, 130),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )

    cv2.imshow(
        "Mouth Open Close Detection",
        frame
    )

    # ==========================================
    # QUIT
    # ==========================================
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break


cap.release()
cv2.destroyAllWindows()
face_mesh.close()