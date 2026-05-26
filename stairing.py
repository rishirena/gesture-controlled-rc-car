import cv2
import mediapipe as mp
import socket
import time
import math

# =========================
# ESP32 SETTINGS
# =========================

ESP32_IP = "192.168.137.101"
PORT = 80

# =========================
# MEDIAPIPE SETUP
# =========================

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

# =========================
# CAMERA
# =========================

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cap.set(3, 640)
cap.set(4, 480)

# =========================
# GLOBALS
# =========================

previous_command = ""
last_send_time = 0

# =========================
# SEND COMMAND
# =========================

def send_command(command):

    global previous_command
    global last_send_time

    current_time = time.time()

    if command != previous_command and current_time - last_send_time > 0.2:

        try:

            s = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            s.settimeout(1)

            s.connect((ESP32_IP, PORT))

            s.send(command.encode())

            s.close()

            print("SENT:", command)

            previous_command = command
            last_send_time = current_time

        except Exception as e:

            print("SOCKET ERROR:", e)

# =========================
# MAIN LOOP
# =========================

while True:

    success, frame = cap.read()

    if not success:
        break

    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    result = hands.process(rgb)

    command = "STOP"

    hand_points = []

    # =========================
    # HAND DETECTION
    # =========================

    if result.multi_hand_landmarks:

        for hand_landmarks in result.multi_hand_landmarks:

            # Draw hand
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            h, w, c = frame.shape

            # Wrist point
            x = int(
                hand_landmarks.landmark[0].x * w
            )

            y = int(
                hand_landmarks.landmark[0].y * h
            )

            hand_points.append((x, y))

            # Draw wrist point
            cv2.circle(
                frame,
                (x, y),
                10,
                (0,0,255),
                -1
            )

    # =========================
    # STEERING LOGIC
    # =========================

    if len(hand_points) == 2:

        x1, y1 = hand_points[0]
        x2, y2 = hand_points[1]

        # Draw steering line
        cv2.line(
            frame,
            (x1, y1),
            (x2, y2),
            (255,0,0),
            5
        )

        # Calculate angle
        angle = math.degrees(
            math.atan2(
                y2 - y1,
                x2 - x1
            )
        )

        print("Angle:", angle)

        # Steering control
        if angle > 20:
            command = "LEFT"

        elif angle < -20:
            command = "RIGHT"

        else:
            command = "FORWARD"

        # Show angle
        cv2.putText(
            frame,
            f'Angle: {int(angle)}',
            (20,100),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0,255,255),
            2
        )

    else:
        command = "STOP"

    # =========================
    # SEND COMMAND
    # =========================

    send_command(command)

    # Show command
    cv2.putText(
        frame,
        f'Command: {command}',
        (20,50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255,0,0),
        2
    )

    # Show camera
    cv2.imshow(
        "Virtual Steering Wheel RC Car",
        frame
    )

    # ESC to exit
    if cv2.waitKey(1) == 27:
        break

# =========================
# CLEANUP
# =========================

cap.release()
cv2.destroyAllWindows()