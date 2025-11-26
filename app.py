# import cv2
# import math
# import time
# from collections import deque
# import mediapipe as mp

# # ---------------- Config ----------------
# PINCH_DIST_PX = 40      # thumb–index distance threshold for "pinch"
# DEBOUNCE_SEC = 0.6      # avoid multiple triggers
# SMOOTHING = 5           # moving average for finger count
# MAX_DIGIT = 5           # demo digits 0–5 to keep it robust & simple

# # --------------- MediaPipe ---------------
# mp_hands = mp.solutions.hands
# mp_drawing = mp.solutions.drawing_utils

# def lm_dist(lm1, lm2, w, h):
#     x1, y1 = int(lm1.x * w), int(lm1.y * h)
#     x2, y2 = int(lm2.x * w), int(lm2.y * h)
#     return math.hypot(x2 - x1, y2 - y1)

# def count_fingers(landmarks):
#     # tip indices and their lower joints (PIP except thumb uses 2)
#     tips = [4, 8, 12, 16, 20]    # thumb, index, middle, ring, pinky
#     pips = [2, 6, 10, 14, 18]

#     cnt = 0
#     # Thumb: sideways (x comparison). Works fine for mirrored webcam most of the time.
#     if landmarks[tips[0]].x < landmarks[pips[0]].x:
#         cnt += 1
#     # Other fingers: tip above pip (y smaller)
#     for ti, pi in zip(tips[1:], pips[1:]):
#         if landmarks[ti].y < landmarks[pi].y:
#             cnt += 1
#     return cnt

# def is_pinch(landmarks, w, h):
#     return lm_dist(landmarks[4], landmarks[8], w, h) < PINCH_DIST_PX

# def op_from_fingers(fingers):
#     # 1:+, 2:-, 3:*, 4:/
#     return {1: '+', 2: '-', 3: '*', 4: '/'}.get(fingers)

# def evaluate(a, b, op):
#     if op == '+': return a + b
#     if op == '-': return a - b
#     if op == '*': return a * b
#     if op == '/':
#         return "Err: div by 0" if b == 0 else a / b
#     return None

# # ---------------- UI ----------------
# class Phase:
#     ENTER_A = 0
#     CHOOSE_OP = 1
#     ENTER_B = 2
#     SHOW_RESULT = 3

# def put_text(frame, text, org, scale=0.9, thickness=2):
#     cv2.putText(frame, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale, (255,255,255), thickness, cv2.LINE_AA)

# def draw_hud(frame, phase, a, b, cur_digit, op, result):
#     h, w = frame.shape[:2]
#     pad = 10
#     cv2.rectangle(frame, (pad, pad), (w - pad, 130), (0, 0, 0), -1)
#     cv2.addWeighted(frame[pad:130, pad:w - pad], 0.45, frame[pad:130, pad:w - pad], 0, 0)

#     put_text(frame, f"A: {a if a is not None else '_'}    Op: {op if op else '_'}    B: {b if b is not None else '_'}",
#              (pad + 14, 50))
#     put_text(frame, f"Current digit: {cur_digit}    Result: {result if result is not None else '_'}",
#              (pad + 14, 85), 0.85, 2)

#     hints = {
#         Phase.ENTER_A: "Show 0–5 with fingers. Pinch to confirm A.",
#         Phase.CHOOSE_OP: "Operator = fingers: 1:+  2:-  3:*  4:/  | Pinch to confirm.",
#         Phase.ENTER_B: "Show 0–5. Pinch to evaluate.",
#         Phase.SHOW_RESULT: "Pinch to start a new calculation. Press Q to quit."
#     }
#     put_text(frame, hints[phase], (pad + 14, 120), 0.7, 1)

# # ---------------- Main ----------------
# def main():
#     cap = cv2.VideoCapture(0)
#     if not cap.isOpened():
#         print("Camera not available.")
#         return

#     hands = mp_hands.Hands(False, max_num_hands=1, min_detection_confidence=0.6, min_tracking_confidence=0.6)

#     phase = Phase.ENTER_A
#     a = None
#     b = None
#     op = None
#     result = None
#     finger_ma = deque(maxlen=SMOOTHING)
#     last_trigger = 0

#     def can_trigger():
#         nonlocal last_trigger
#         t = time.time()
#         if t - last_trigger >= DEBOUNCE_SEC:
#             last_trigger = t
#             return True
#         return False

#     while True:
#         ok, frame = cap.read()
#         if not ok:
#             break
#         frame = cv2.flip(frame, 1)
#         h, w = frame.shape[:2]
#         rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         out = hands.process(rgb)

#         cur_digit = 0
#         live_op = op

#         if out.multi_hand_landmarks:
#             lm = out.multi_hand_landmarks[0].landmark
#             mp_drawing.draw_landmarks(frame, out.multi_hand_landmarks[0], mp_hands.HAND_CONNECTIONS)

#             fingers = count_fingers(lm)
#             finger_ma.append(fingers)
#             cur_digit = round(sum(finger_ma) / max(1, len(finger_ma)))
#             cur_digit = max(0, min(MAX_DIGIT, cur_digit))

#             pinch = is_pinch(lm, w, h)

#             if phase == Phase.ENTER_A:
#                 if pinch and can_trigger():
#                     a = cur_digit
#                     phase = Phase.CHOOSE_OP

#             elif phase == Phase.CHOOSE_OP:
#                 live_op = op_from_fingers(cur_digit) or op
#                 op = live_op
#                 if pinch and op and can_trigger():
#                     phase = Phase.ENTER_B

#             elif phase == Phase.ENTER_B:
#                 if pinch and can_trigger():
#                     b = cur_digit
#                     result = evaluate(a, b, op)
#                     phase = Phase.SHOW_RESULT

#             elif phase == Phase.SHOW_RESULT:
#                 if pinch and can_trigger():
#                     a = b = None
#                     op = None
#                     result = None
#                     finger_ma.clear()
#                     phase = Phase.ENTER_A
#         else:
#             finger_ma.clear()

#         draw_hud(frame, phase, a, b, cur_digit, op, result)
#         cv2.imshow("Hand Gesture Calculator (Simple)", frame)

#         key = cv2.waitKey(1) & 0xFF
#         if key == 27 or key == ord('q'):
#             break

#     hands.close()
#     cap.release()
#     cv2.destroyAllWindows()

# if __name__ == "__main__":
#     main()






import cv2
import math
import time
from collections import deque
import mediapipe as mp

# ------------- Config -------------
HOLD_TIME = 5.0        # seconds to hold a gesture to auto-confirm
SMOOTHING = 5          # moving average window for finger count
MAX_DIGIT = 5          # allowed digits 0..5
MIN_DETECTION_CONF = 0.6
MIN_TRACKING_CONF = 0.6
PINCH_DIST_PX = 40     # distance threshold for pinch (thumb-index)

# ------------- MediaPipe -------------
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# ------------- Helpers -------------
def lm_dist(lm1, lm2, w, h):
    x1, y1 = int(lm1.x * w), int(lm1.y * h)
    x2, y2 = int(lm2.x * w), int(lm2.y * h)
    return math.hypot(x2 - x1, y2 - y1)

def count_fingers(landmarks):
    tips = [4, 8, 12, 16, 20]
    pips = [2, 6, 10, 14, 18]
    cnt = 0
    # thumb: compare x (sideways)
    if landmarks[tips[0]].x < landmarks[pips[0]].x:
        cnt += 1
    # other fingers: tip above pip
    for ti, pi in zip(tips[1:], pips[1:]):
        if landmarks[ti].y < landmarks[pi].y:
            cnt += 1
    return cnt

def is_pinch(landmarks, w, h):
    # thumb tip (4) & index tip (8)
    return lm_dist(landmarks[4], landmarks[8], w, h) < PINCH_DIST_PX

def op_from_fingers(fingers):
    return {1: '+', 2: '-', 3: '*', 4: '/'}.get(fingers)

def evaluate(a, b, op):
    if op == '+': return a + b
    if op == '-': return a - b
    if op == '*': return a * b
    if op == '/':
        return "Err: div by 0" if b == 0 else a / b
    return None

# ------------- UI -------------
class Phase:
    ENTER_A = 0
    CHOOSE_OP = 1
    ENTER_B = 2
    SHOW_RESULT = 3

def put_text(frame, text, org, scale=0.85, thickness=2):
    cv2.putText(frame, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale, (255,255,255), thickness, cv2.LINE_AA)

def draw_hud(frame, phase, a, b, cur_digit, op, result, hold_progress, hint):
    h, w = frame.shape[:2]
    pad = 10
    cv2.rectangle(frame, (pad, pad), (w - pad, 140), (0, 0, 0), -1)
    cv2.addWeighted(frame[pad:140, pad:w - pad], 0.45, frame[pad:140, pad:w - pad], 0, 0)

    put_text(frame, f"A: {a if a is not None else '_'}    Op: {op if op else '_'}    B: {b if b is not None else '_'}",
             (pad + 14, 50))
    put_text(frame, f"Current digit: {cur_digit}    Result: {result if result is not None else '_'}",
             (pad + 14, 90), 0.8, 2)

    phase_hints = {
        Phase.ENTER_A: f"Hold a number (0–5) steady for {int(HOLD_TIME)}s to lock A.",
        Phase.CHOOSE_OP: f"Hold operator fingers: 1:+ 2:- 3:* 4:/ for {int(HOLD_TIME)}s to lock.",
        Phase.ENTER_B: f"Hold a number (0–5) steady for {int(HOLD_TIME)}s to lock B & evaluate.",
        Phase.SHOW_RESULT: "Result shown. Pinch (thumb+index) to reset instantly."
    }
    put_text(frame, phase_hints[phase], (pad + 14, 122), 0.6, 1)

    # hold progress bar
    if hold_progress is not None:
        bar_w = 200
        bx = w - pad - bar_w
        by = 20
        cv2.rectangle(frame, (bx, by), (bx + bar_w, by + 14), (100,100,100), 1)
        filled = int(bar_w * min(1.0, hold_progress))
        cv2.rectangle(frame, (bx, by), (bx + filled, by + 14), (50,200,50), -1)
        put_text(frame, f"HOLD {int(hold_progress*100)}%", (bx, by + 36), 0.6, 1)
    if hint:
        put_text(frame, hint, (14, 140), 0.6, 1)

# ------------- Main -------------
def main():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Camera not available.")
        return

    hands = mp_hands.Hands(False, max_num_hands=1,
                           min_detection_confidence=MIN_DETECTION_CONF,
                           min_tracking_confidence=MIN_TRACKING_CONF)

    phase = Phase.ENTER_A
    a = None
    b = None
    op = None
    result = None

    finger_ma = deque(maxlen=SMOOTHING)

    # stable-detection state
    stable_value = None
    stable_since = None
    hold_time = HOLD_TIME
    hint = ""

    # reset debounce
    last_reset_time = 0.0
    RESET_DEBOUNCE = 0.6  # seconds to avoid accidental double-reset

    def reset_stable():
        nonlocal stable_value, stable_since
        stable_value = None
        stable_since = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        res = hands.process(rgb)

        cur_digit = 0
        hold_progress = None
        hint = ""

        pinch_detected = False
        lm = None

        if res.multi_hand_landmarks:
            lm = res.multi_hand_landmarks[0].landmark
            mp_drawing.draw_landmarks(frame, res.multi_hand_landmarks[0], mp_hands.HAND_CONNECTIONS)

            fingers = count_fingers(lm)
            finger_ma.append(fingers)
            cur_digit = round(sum(finger_ma) / max(1, len(finger_ma)))
            cur_digit = max(0, min(MAX_DIGIT, cur_digit))

            # detect pinch for possible reset in SHOW_RESULT
            pinch_detected = is_pinch(lm, w, h)

            # Determine observed value based on phase
            observed = None
            if phase in (Phase.ENTER_A, Phase.ENTER_B):
                observed = cur_digit
            elif phase == Phase.CHOOSE_OP:
                observed = op_from_fingers(cur_digit)

            # Check stable / hold
            if observed is not None:
                if stable_value == observed:
                    if stable_since is None:
                        stable_since = time.time()
                    elapsed = time.time() - stable_since
                    hold_progress = min(1.0, elapsed / hold_time)
                    if elapsed >= hold_time:
                        if phase == Phase.ENTER_A:
                            a = observed
                            phase = Phase.CHOOSE_OP
                            reset_stable()
                            finger_ma.clear()
                            hint = f"Locked A = {a}"
                        elif phase == Phase.CHOOSE_OP:
                            op = observed
                            phase = Phase.ENTER_B
                            reset_stable()
                            finger_ma.clear()
                            hint = f"Locked Op = {op}"
                        elif phase == Phase.ENTER_B:
                            b = observed
                            result = evaluate(a, b, op)
                            phase = Phase.SHOW_RESULT
                            reset_stable()
                            finger_ma.clear()
                            hint = f"Locked B = {b}"
                else:
                    stable_value = observed
                    stable_since = time.time()
                    hold_progress = 0.0
            else:
                reset_stable()
        else:
            finger_ma.clear()
            reset_stable()

        # --- SHOW_RESULT: reset instantly on pinch ---
        if phase == Phase.SHOW_RESULT and lm is not None and pinch_detected:
            now = time.time()
            if now - last_reset_time >= RESET_DEBOUNCE:
                # Reset everything
                a = b = None
                op = None
                result = None
                phase = Phase.ENTER_A
                reset_stable()
                finger_ma.clear()
                hint = "Reset — start new calculation (by pinch)."
                last_reset_time = now

        draw_hud(frame, phase, a, b, cur_digit, op, result, hold_progress, hint)
        cv2.imshow("Hand Gesture Calculator — Hold 5s (Pinch to Reset)", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == 27 or key == ord('q'):
            break

    hands.close()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
