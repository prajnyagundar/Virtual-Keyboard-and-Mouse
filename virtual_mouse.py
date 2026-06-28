import cv2
import mediapipe as mp
import pyautogui
import time
from database_manager import record_click

def run_virtual_mouse_app(username=None):
    print(f"Starting Virtual Mouse for {username if username else 'User'}")

    # Camera setup
    cap = cv2.VideoCapture(0)
    cap.set(3, 1920)
    cap.set(4, 1080)

    hand_detector = mp.solutions.hands.Hands(max_num_hands=1)
    drawing_utils = mp.solutions.drawing_utils
    screen_w, screen_h = pyautogui.size()

    click_delay = 0.5
    last_click_time = 0

    def fingers_close(p1, p2):
        return abs(p1.x - p2.x) < 0.03 and abs(p1.y - p2.y) < 0.03

    while True:
        success, frame = cap.read()
        if not success:
            continue

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hand_detector.process(rgb_frame)
        hands = result.multi_hand_landmarks
        frame_h, frame_w, _ = frame.shape

        gesture_text = ""
        if hands:
            for hand in hands:
                # Draw landmarks with larger circles for visibility
                drawing_utils.draw_landmarks(
                    frame, hand, mp.solutions.hands.HAND_CONNECTIONS,
                    drawing_utils.DrawingSpec(color=(0,255,255), thickness=2, circle_radius=5),
                    drawing_utils.DrawingSpec(color=(255,0,255), thickness=2, circle_radius=3)
                )
                lm = hand.landmark

                # Get all fingertip positions
                tips = {
                    'Thumb': lm[4],
                    'Index': lm[8],
                    'Middle': lm[12],
                    'Ring': lm[16],
                    'Little': lm[20]
                }
                tip_colors = {
                    'Thumb': (0,0,255),
                    'Index': (0,255,255),
                    'Middle': (0,255,0),
                    'Ring': (255,0,0),
                    'Little': (255,255,0)
                }
                for name, tip in tips.items():
                    cx, cy = int(tip.x * frame_w), int(tip.y * frame_h)
                    cv2.circle(frame, (cx, cy), 18, tip_colors[name], -1)
                    cv2.putText(frame, name, (cx-20, cy-25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, tip_colors[name], 2)

                # Draw a much bigger, multi-layered highlighted cursor at the index fingertip
                index_tip = lm[8]
                index_x = int(index_tip.x * screen_w)
                index_y = int(index_tip.y * screen_h)
                ix_cam = int(index_tip.x * frame_w)
                iy_cam = int(index_tip.y * frame_h)
                # Outer thick ring
                cv2.circle(frame, (ix_cam, iy_cam), 50, (0,255,255), 8)
                # Middle ring
                cv2.circle(frame, (ix_cam, iy_cam), 35, (255,0,0), 6)
                # Filled center
                cv2.circle(frame, (ix_cam, iy_cam), 18, (0,255,255), -1)
                cv2.circle(frame, (ix_cam, iy_cam), 8, (0,0,0), -1)
                pyautogui.moveTo(index_x, index_y)

                now = time.time()

                thumb_tip = lm[4]
                middle_tip = lm[12]
                ring_tip = lm[16]

                # Left Click: Index + Thumb
                if fingers_close(index_tip, thumb_tip) and now - last_click_time > click_delay:
                    pyautogui.click()
                    last_click_time = now
                    gesture_text = "Left Click"
                    # Record click in database
                    if username:
                        try:
                            record_click(username, 'left')
                        except Exception as e:
                            print(f"Error recording click: {e}")
                # Right Click: Index + Middle
                elif fingers_close(index_tip, middle_tip) and now - last_click_time > click_delay:
                    pyautogui.rightClick()
                    last_click_time = now
                    gesture_text = "Right Click"
                    # Record click in database
                    if username:
                        try:
                            record_click(username, 'right')
                        except Exception as e:
                            print(f"Error recording click: {e}")
                # Scroll: Ring finger high or low
                elif ring_tip.y < index_tip.y - 0.1 and now - last_click_time > click_delay:
                    pyautogui.scroll(300)
                    last_click_time = now
                    gesture_text = "Scroll Up"
                    # Record scroll in database
                    if username:
                        try:
                            record_click(username, 'scroll')
                        except Exception as e:
                            print(f"Error recording scroll: {e}")
                elif ring_tip.y > index_tip.y + 0.1 and now - last_click_time > click_delay:
                    pyautogui.scroll(-300)
                    last_click_time = now
                    gesture_text = "Scroll Down"
                    # Record scroll in database
                    if username:
                        try:
                            record_click(username, 'scroll')
                        except Exception as e:
                            print(f"Error recording scroll: {e}")

        # Show gesture feedback
        if gesture_text:
            cv2.putText(frame, gesture_text, (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0,0,255), 5)

        # Resize the camera feed to a small overlay (e.g., 400x300) and show at bottom right
        overlay_h, overlay_w = 300, 400
        small_frame = cv2.resize(frame, (overlay_w, overlay_h))
        # Create a named window for the overlay and set it always on top
        cv2.namedWindow("Virtual Mouse Overlay", cv2.WINDOW_NORMAL)
        cv2.resizeWindow("Virtual Mouse Overlay", overlay_w, overlay_h)
        cv2.moveWindow("Virtual Mouse Overlay", screen_w - overlay_w - 20, screen_h - overlay_h - 60)
        # Show the overlay window
        cv2.imshow("Virtual Mouse Overlay", small_frame)

        # Optionally, hide the main camera window (comment out if you want both)
        # cv2.destroyWindow("Virtual Mouse")

        if cv2.waitKey(1) == 27:  # ESC to exit
            break

    cap.release()
    cv2.destroyAllWindows()
