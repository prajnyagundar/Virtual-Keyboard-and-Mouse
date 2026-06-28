import cv2

class Key():
    def __init__(self, x, y, w, h, text):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.text = text

    def drawKey(self, frame, color_bg, color_text, alpha, text_to_display=None, fontScale=None):
        overlay = frame.copy()
        cv2.rectangle(overlay, (self.x, self.y), (self.x + self.w, self.y + self.h), color_bg, cv2.FILLED)
        cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0, frame)

        display_text = self.text if text_to_display is None else text_to_display

        if fontScale is None:
            fontScale = min(self.w, self.h) / 40
            fontScale = max(fontScale, 0.5)

        font = cv2.FONT_HERSHEY_PLAIN
        text_size = cv2.getTextSize(display_text, font, fontScale, 2)[0]
        text_x = self.x + (self.w - text_size[0]) // 2
        text_y = self.y + (self.h + text_size[1]) // 2
        cv2.putText(frame, display_text, (text_x, text_y), font, fontScale, color_text, 2)

    def isOver(self, x, y):
        return self.x < x < self.x + self.w and self.y < y < self.y + self.h
