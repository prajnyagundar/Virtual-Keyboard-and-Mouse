import cv2
import mediapipe as mp
import numpy as np
import time
from collections import deque

class GestureRecognizer:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Initialize hand detection
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        # Gesture history for smoothing
        self.gesture_history = deque(maxlen=5)
        
        # Define gestures
        self.gestures = {
            'fist': '✊',
            'open_palm': '🖐️',
            'thumbs_up': '👍',
            'thumbs_down': '👎',
            'peace': '✌️',
            'ok': '👌',
            'point': '👆',
            'rock_on': '🤘',
            'wave': '👋',
            'heart': '💖'
        }
        
        # Gesture patterns (landmark relationships)
        self.gesture_patterns = {
            'fist': self._is_fist,
            'open_palm': self._is_open_palm,
            'thumbs_up': self._is_thumbs_up,
            'thumbs_down': self._is_thumbs_down,
            'peace': self._is_peace,
            'ok': self._is_ok,
            'point': self._is_point,
            'rock_on': self._is_rock_on,
            'wave': self._is_wave,
            'heart': self._is_heart
        }
        
    def _calculate_distance(self, point1, point2):
        """Calculate Euclidean distance between two points"""
        return np.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)
    
    def _calculate_angle(self, point1, point2, point3):
        """Calculate angle between three points"""
        a = np.array([point1.x, point1.y])
        b = np.array([point2.x, point2.y])
        c = np.array([point3.x, point3.y])
        
        ba = a - b
        bc = c - b
        
        cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
        angle = np.arccos(np.clip(cosine_angle, -1.0, 1.0))
        
        return np.degrees(angle)
    
    def _is_fist(self, landmarks):
        """Detect if hand is in a fist position"""
        # Check if all fingers are closed
        finger_tips = [8, 12, 16, 20]  # Index, middle, ring, little finger tips
        finger_mids = [6, 10, 14, 18]  # Middle joints
        
        closed_fingers = 0
        for tip, mid in zip(finger_tips, finger_mids):
            if landmarks[tip].y > landmarks[mid].y:
                closed_fingers += 1
                
        return closed_fingers >= 3  # At least 3 fingers closed
    
    def _is_open_palm(self, landmarks):
        """Detect if hand is open with all fingers extended"""
        finger_tips = [8, 12, 16, 20]
        finger_mids = [6, 10, 14, 18]
        
        open_fingers = 0
        for tip, mid in zip(finger_tips, finger_mids):
            if landmarks[tip].y < landmarks[mid].y:
                open_fingers += 1
                
        return open_fingers >= 4  # All fingers open
    
    def _is_thumbs_up(self, landmarks):
        """Detect thumbs up gesture"""
        # Thumb should be pointing up
        thumb_tip = landmarks[4]
        thumb_ip = landmarks[3]
        thumb_mcp = landmarks[2]
        
        # Check if thumb is extended upward
        if thumb_tip.y < thumb_ip.y < thumb_mcp.y:
            # Check if other fingers are closed
            finger_tips = [8, 12, 16, 20]
            finger_mids = [6, 10, 14, 18]
            
            closed_fingers = 0
            for tip, mid in zip(finger_tips, finger_mids):
                if landmarks[tip].y > landmarks[mid].y:
                    closed_fingers += 1
                    
            return closed_fingers >= 3
        return False
    
    def _is_thumbs_down(self, landmarks):
        """Detect thumbs down gesture"""
        # Thumb should be pointing down
        thumb_tip = landmarks[4]
        thumb_ip = landmarks[3]
        thumb_mcp = landmarks[2]
        
        # Check if thumb is extended downward
        if thumb_tip.y > thumb_ip.y > thumb_mcp.y:
            # Check if other fingers are closed
            finger_tips = [8, 12, 16, 20]
            finger_mids = [6, 10, 14, 18]
            
            closed_fingers = 0
            for tip, mid in zip(finger_tips, finger_mids):
                if landmarks[tip].y > landmarks[mid].y:
                    closed_fingers += 1
                    
            return closed_fingers >= 3
        return False
    
    def _is_peace(self, landmarks):
        """Detect peace sign (index and middle finger up)"""
        # Index and middle finger should be up
        index_tip = landmarks[8]
        middle_tip = landmarks[12]
        index_mid = landmarks[6]
        middle_mid = landmarks[10]
        
        # Check if index and middle are up
        if (index_tip.y < index_mid.y and middle_tip.y < middle_mid.y):
            # Check if ring and little finger are down
            ring_tip = landmarks[16]
            little_tip = landmarks[20]
            ring_mid = landmarks[14]
            little_mid = landmarks[18]
            
            if (ring_tip.y > ring_mid.y and little_tip.y > little_mid.y):
                return True
        return False
    
    def _is_ok(self, landmarks):
        """Detect OK sign (thumb and index finger forming a circle)"""
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        
        # Check if thumb and index are close together (forming a circle)
        distance = self._calculate_distance(thumb_tip, index_tip)
        return distance < 0.05  # Threshold for circle formation
    
    def _is_point(self, landmarks):
        """Detect pointing gesture (index finger extended)"""
        index_tip = landmarks[8]
        index_mid = landmarks[6]
        
        # Index finger should be up
        if index_tip.y < index_mid.y:
            # Other fingers should be down
            finger_tips = [12, 16, 20]  # Middle, ring, little
            finger_mids = [10, 14, 18]
            
            closed_fingers = 0
            for tip, mid in zip(finger_tips, finger_mids):
                if landmarks[tip].y > landmarks[mid].y:
                    closed_fingers += 1
                    
            return closed_fingers >= 2
        return False
    
    def _is_rock_on(self, landmarks):
        """Detect rock on gesture (index and little finger up)"""
        index_tip = landmarks[8]
        little_tip = landmarks[20]
        index_mid = landmarks[6]
        little_mid = landmarks[18]
        
        # Index and little finger should be up
        if (index_tip.y < index_mid.y and little_tip.y < little_mid.y):
            # Middle and ring finger should be down
            middle_tip = landmarks[12]
            ring_tip = landmarks[16]
            middle_mid = landmarks[10]
            ring_mid = landmarks[14]
            
            if (middle_tip.y > middle_mid.y and ring_tip.y > ring_mid.y):
                return True
        return False
    
    def _is_wave(self, landmarks):
        """Detect waving gesture (all fingers extended and moving)"""
        # This is a simplified wave detection
        # In a real implementation, you'd track movement over time
        return self._is_open_palm(landmarks)
    
    def _is_heart(self, landmarks):
        """Detect heart gesture (thumbs and index fingers forming heart shape)"""
        # This is a simplified heart detection
        # Would need more complex logic for actual heart shape
        thumb_tip = landmarks[4]
        index_tip = landmarks[8]
        
        # Check if thumb and index are close
        distance = self._calculate_distance(thumb_tip, index_tip)
        return distance < 0.03
    
    def recognize_gesture(self, landmarks):
        """Recognize gesture from hand landmarks"""
        if not landmarks:
            return None
            
        detected_gestures = []
        
        for gesture_name, gesture_func in self.gesture_patterns.items():
            if gesture_func(landmarks):
                detected_gestures.append(gesture_name)
        
        # Return the most likely gesture (first detected)
        if detected_gestures:
            return detected_gestures[0]
        return None
    
    def process_frame(self, frame):
        """Process frame and detect gestures"""
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.hands.process(rgb_frame)
        
        gesture_info = []
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks
                self.mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style()
                )
                
                # Recognize gesture
                gesture = self.recognize_gesture(hand_landmarks.landmark)
                
                if gesture:
                    # Add to history for smoothing
                    self.gesture_history.append(gesture)
                    
                    # Get most common gesture in history (smoothing)
                    if len(self.gesture_history) >= 3:
                        from collections import Counter
                        most_common = Counter(self.gesture_history).most_common(1)[0][0]
                        gesture = most_common
                    
                    # Get hand position for display
                    wrist = hand_landmarks.landmark[0]
                    h, w, _ = frame.shape
                    x, y = int(wrist.x * w), int(wrist.y * h)
                    
                    gesture_info.append({
                        'gesture': gesture,
                        'emoji': self.gestures[gesture],
                        'position': (x, y)
                    })
        
        return frame, gesture_info
    
    def draw_gesture_info(self, frame, gesture_info):
        """Draw gesture information on frame"""
        for info in gesture_info:
            gesture, emoji, (x, y) = info
            
            # Draw background rectangle
            text = f"{emoji} {gesture.replace('_', ' ').title()}"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.8
            thickness = 2
            
            # Get text size
            (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
            
            # Draw background
            cv2.rectangle(frame, 
                         (x - 10, y - text_height - 20),
                         (x + text_width + 10, y + 10),
                         (0, 0, 0), -1)
            
            # Draw text
            cv2.putText(frame, text, (x, y), font, font_scale, (255, 255, 255), thickness)
            
            # Draw gesture-specific effects
            if gesture == 'thumbs_up':
                cv2.circle(frame, (x + text_width + 30, y - text_height//2), 15, (0, 255, 0), -1)
            elif gesture == 'thumbs_down':
                cv2.circle(frame, (x + text_width + 30, y - text_height//2), 15, (0, 0, 255), -1)
            elif gesture == 'peace':
                # Draw peace symbol
                cv2.putText(frame, "✌️", (x + text_width + 30, y - text_height//2), 
                           font, 1.5, (255, 255, 0), thickness)
        
        return frame
    
    def get_gesture_commands(self, gesture):
        """Convert gestures to commands"""
        gesture_commands = {
            'fist': 'STOP',
            'open_palm': 'GO',
            'thumbs_up': 'LIKE',
            'thumbs_down': 'DISLIKE',
            'peace': 'PEACE',
            'ok': 'OK',
            'point': 'SELECT',
            'rock_on': 'ROCK',
            'wave': 'WAVE',
            'heart': 'LOVE'
        }
        
        return gesture_commands.get(gesture, 'UNKNOWN')

def run_gesture_demo():
    """Run a demo of the gesture recognition system"""
    cap = cv2.VideoCapture(0)
    recognizer = GestureRecognizer()
    
    print("Gesture Recognition Demo")
    print("Press 'q' to quit")
    print("Supported gestures:")
    for gesture, emoji in recognizer.gestures.items():
        print(f"  {emoji} {gesture.replace('_', ' ').title()}")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Process frame for gesture recognition
        frame, gesture_info = recognizer.process_frame(frame)
        
        # Draw gesture information
        frame = recognizer.draw_gesture_info(frame, gesture_info)
        
        # Display instructions
        cv2.putText(frame, "Show hand gestures to camera", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame, "Press 'q' to quit", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Show detected gestures
        if gesture_info:
            for i, info in enumerate(gesture_info):
                command = recognizer.get_gesture_commands(info['gesture'])
                cv2.putText(frame, f"Command: {command}", (10, 90 + i*30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        cv2.imshow('Gesture Recognition Demo', frame)
        
        if cv2.waitKey(1) == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_gesture_demo() 