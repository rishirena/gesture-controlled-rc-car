import cv2
import mediapipe as mp
import socket
import time

# =========================
# ESP32 SETTINGS
# =========================

ESP32_IP = "192.168.137.71"
PORT = 80

# =========================
# MEDIAPIPE SETUP
# =========================

mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

mp_draw = mp.solutions.drawing_utils

# =========================
# CAMERA SETUP
# =========================

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

cap.set(3, 640)
cap.set(4, 480)

# =========================
# GLOBAL VARIABLES
# =========================

previous_command = ""
last_send_time = 0

# =========================
# SEND COMMAND FUNCTION
# =========================

def send_command(command):

    global previous_command
    global last_send_time

    current_time = time.time()

    # Prevent spam sending
    if command != previous_command and current_time - last_send_time > 0.3:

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
# FINGER COUNT FUNCTION
# =========================

def count_fingers(hand_landmarks):

    fingers = []

    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other fingers
    tips = [8, 12, 16, 20]

    for tip in tips:

        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers.count(1)

# =========================
# MAIN LOOP
# =========================

while True:

    success, frame = cap.read()

    if not success:
        print("Camera Error")
        break

    # Flip frame
    frame = cv2.flip(frame, 1)

    # Convert to RGB
    rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    # Hand processing
    result = hands.process(rgb)

    command = "STOP"

    finger_count = 0

    # Detect hands
    if result.multi_hand_landmarks:

        for hand_landmarks in result.multi_hand_landmarks:

            # Draw hand skeleton
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            # Count fingers
            finger_count = count_fingers(
                hand_landmarks
            )

            print("Finger Count:", finger_count)

            # =========================
            # GESTURE MAPPING
            # =========================

            # 1 Finger = Left
            if finger_count == 1:
                command = "LEFT"

            # 2 Fingers = Forward
            elif finger_count == 2:
                command = "FORWARD"

            # 3 Fingers = Right
            elif finger_count == 3:
                command = "RIGHT"

            # 4 Fingers = Backward
            elif finger_count == 4:
                command = "BACKWARD"

            # 5 Fingers = Stop
            elif finger_count == 5:
                command = "STOP"

    # Send command to ESP32
    send_command(command)

    # Display finger count
    cv2.putText(
        frame,
        f'Fingers: {finger_count}',
        (20,50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0,255,0),
        2
    )

    # Display command
    cv2.putText(
        frame,
        f'Command: {command}',
        (20,100),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (255,0,0),
        2
    )

    # Show window
    cv2.imshow(
        "Gesture RC Car",
        frame
    )

    # ESC exit
    if cv2.waitKey(1) == 27:
        break

# =========================
# CLEANUP
# =========================

cap.release()
cv2.destroyAllWindows()