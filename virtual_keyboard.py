import sqlite3
import time
from tkinter import messagebox
import cv2
from pynput.keyboard import Controller

from handTracker import HandTracker
from keys import Key
from database_manager import record_keystroke

def run_virtual_keyboard_app(username, getMousPos=None):
    # Initialize global state variables
    show = True
    previousClick = 0
    clickedX, clickedY = 0, 0
    mouseX, mouseY = 0, 0

    # Default mouse callback if not passed
    if getMousPos is None:
        def getMousPos(event, x, y, flags, param):
            nonlocal mouseX, mouseY, clickedX, clickedY
            if event == cv2.EVENT_MOUSEMOVE:
                mouseX, mouseY = x, y
            elif event == cv2.EVENT_LBUTTONDOWN:
                clickedX, clickedY = x, y

    print(f"User '{username}' successfully logged in.")
    messagebox.showinfo("Login Success", f"Welcome, {username}! Virtual Keyboard is starting.")

    conn_typed_text = sqlite3.connect('virtual_keyboard_data.db')
    cursor = conn_typed_text.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS typed_text (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text_content TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn_typed_text.commit()

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        messagebox.showerror("Webcam Error", "Could not open webcam.")
        return

    ret, frame_test = cap.read()
    if not ret:
        messagebox.showerror("Webcam Error", "Could not read frame.")
        cap.release()
        return

    frameHeight, frameWidth, _ = frame_test.shape

    # Dynamically fit keyboard to screen
    total_keyboard_width = int(frameWidth * 0.9)
    w = (total_keyboard_width - 9 * 5) // 10  # 10 keys per row, 9 gaps
    h = int(frameHeight * 0.09)  # About 11% of height per row (4 rows)
    startX = (frameWidth - (w * 10 + 9 * 5)) // 2  # Centered horizontally
    startY = int(frameHeight * 0.55)  # Lower half of the screen
    keys = []
    letters = list("QWERTYUIOPASDFGHJKLZXCVBNM")
    for i, l in enumerate(letters):
        if i < 10:
            keys.append(Key(startX + i * (w + 5), startY, w, h, l))
        elif i < 19:
            keys.append(Key(startX + (i - 10) * (w + 5) + w // 2, startY + h + 5, w, h, l))
        else:
            keys.append(Key(startX + (i - 19) * (w + 5) + w, startY + 2 * h + 10, w, h, l))

    keys.append(Key(startX + 2 * w + 15, startY + 3 * h + 15, 6 * w, h, "Space"))
    keys.append(Key(startX + 9 * w + 40, startY + 2 * h + 10, w, h, "clr"))
    keys.append(Key(startX + 8 * w + 35, startY + 3 * h + 15, 2 * w + 5, h, "<--"))

    showKey = Key(frameWidth - 120, 5, 80, 50, 'Show')
    exitKey = Key(frameWidth - 120, 65, 80, 50, 'Exit')
    textBox = Key(startX, startY - h - 5, 10 * w + 9 * 5, h, '')

    tracker = HandTracker(detectionCon=0.8)
    keyboard = Controller()

    # Set full screen display
    cv2.namedWindow('video', cv2.WND_PROP_FULLSCREEN)
    cv2.setWindowProperty('video', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)
    cv2.setMouseCallback('video', getMousPos)

    # THEME COLORS (Cyan Theme)
    BG_COLOR = (30, 32, 40)             # Background overlay
    KEY_COLOR = (0, 200, 255)           # Cyan key normal
    KEY_HOVER_COLOR = (100, 255, 255)   # Lighter cyan for hover
    TEXT_COLOR = (255, 255, 255)        # White text for contrast
    ACCENT_COLOR = (0, 255, 255)        # Bright cyan accent (not used, but for future)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        frame = tracker.findHands(frame)
        lmList = tracker.getPostion(frame, draw=True)

        # Draw background overlay for dark theme
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frameWidth, frameHeight), BG_COLOR, -1)
        frame = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)

        signTipX = signTipY = thumbTipX = thumbTipY = 0
        if lmList:
            signTipX, signTipY = lmList[8][1], lmList[8][2]
            thumbTipX, thumbTipY = lmList[4][1], lmList[4][2]
            print("Index finger:", lmList[8], "Thumb:", lmList[4])

        current_time = time.time()

        showKey.text = "Hide" if show else "Show"
        showKey.drawKey(frame, KEY_COLOR, TEXT_COLOR, 0.8, fontScale=0.5)
        exitKey.drawKey(frame, KEY_COLOR, TEXT_COLOR, 0.8, fontScale=0.5)

        if (showKey.isOver(clickedX, clickedY) or showKey.isOver(signTipX, signTipY)) and (current_time - previousClick > 0.3):
            show = not show
            previousClick = current_time
            clickedX, clickedY = 0, 0
        elif (exitKey.isOver(clickedX, clickedY) or exitKey.isOver(signTipX, signTipY)) and (current_time - previousClick > 0.3):
            break

        if show:
            textBox.drawKey(frame, KEY_COLOR, TEXT_COLOR, 0.9, text_to_display=textBox.text)
            for k in keys:
                is_hovered = k.isOver(mouseX, mouseY) or k.isOver(signTipX, signTipY)
                alpha = 0.9 if is_hovered else 0.7
                key_bg = KEY_HOVER_COLOR if is_hovered else KEY_COLOR

                # Only type if index and thumb are touching (normalized distance)
                fingers_touching = False
                if lmList:
                    # Get normalized coordinates (0-1) for index and thumb tips
                    h_img, w_img, _ = frame.shape
                    ix_n, iy_n = lmList[8][1] / w_img, lmList[8][2] / h_img
                    tx_n, ty_n = lmList[4][1] / w_img, lmList[4][2] / h_img
                    if abs(ix_n - tx_n) < 0.04 and abs(iy_n - ty_n) < 0.04:  # Normalized threshold
                        fingers_touching = True

                if fingers_touching and (k.isOver(signTipX, signTipY)) and (current_time - previousClick > 0.3):
                    if k.text == '<--':
                        textBox.text = textBox.text[:-1]
                    elif k.text == 'clr':
                        textBox.text = ''
                    elif len(textBox.text) < 30:
                        textBox.text += " " if k.text == "Space" else k.text
                        if k.text not in ['<--', 'clr']:
                            keyboard.press(k.text)
                            # Record keystroke in database
                            try:
                                record_keystroke(username)
                            except Exception as e:
                                print(f"Error recording keystroke: {e}")
                            cursor.execute("INSERT INTO typed_text (text_content) VALUES (?)", (textBox.text,))
                            conn_typed_text.commit()

                    previousClick = current_time
                    clickedX, clickedY = 0, 0

                k.drawKey(frame, key_bg, TEXT_COLOR, alpha=alpha)

        cv2.imshow('video', frame)
        if cv2.waitKey(1) == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
    conn_typed_text.close()

# ✅ Entry point to test directly
if __name__ == "__main__":
    run_virtual_keyboard_app("TestUser")
