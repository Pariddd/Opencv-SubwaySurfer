import cv2
import mediapipe as mp
import pyautogui
import time

pyautogui.FAILSAFE = False

COOLDOWN = 0.6
last_action_time = 0
last_gesture = "NONE"

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

def fingers_up(hand):
    tips = [4, 8, 12, 16, 20]
    fingers = []

    fingers.append(hand.landmark[4].x < hand.landmark[3].x)

    for i in range(1, 5):
        fingers.append(
            hand.landmark[tips[i]].y <
            hand.landmark[tips[i] - 2].y
        )
    return fingers

def can_do_action():
    global last_action_time
    now = time.time()
    if now - last_action_time > COOLDOWN:
        last_action_time = now
        return True
    return False

def send_key(key):
    if can_do_action():
        pyautogui.press(key)

print("🎮 Fokuskan game Subway Surfers (Fullscreen)")
print("❌ Jangan klik window kamera")
print("✅ Tekan Q untuk keluar")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    frame = cv2.resize(frame, (640, 480))
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    result = hands.process(rgb)

    current_gesture = "NONE"

    if result.multi_hand_landmarks:
        hand = result.multi_hand_landmarks[0]
        finger_state = fingers_up(hand)

        if finger_state == [1, 1, 1, 1, 1]:
            current_gesture = "JUMP"
        elif finger_state == [0, 0, 0, 0, 0]:
            current_gesture = "ROLL"
        elif finger_state == [0, 1, 0, 0, 0]:
            current_gesture = "LEFT"
        elif finger_state == [0, 1, 1, 0, 0]:
            current_gesture = "RIGHT"

        mp_draw.draw_landmarks(
            frame, hand, mp_hands.HAND_CONNECTIONS
        )

    if current_gesture != last_gesture:
        if current_gesture == "JUMP":
            send_key("up")
        elif current_gesture == "ROLL":
            send_key("down")
        elif current_gesture == "LEFT":
            send_key("left")
        elif current_gesture == "RIGHT":
            send_key("right")

        last_gesture = current_gesture

    cv2.putText(frame, f"Gesture: {current_gesture}",
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1, (0,255,0), 2)

    cv2.imshow("Subway Surfers Gesture Control", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
