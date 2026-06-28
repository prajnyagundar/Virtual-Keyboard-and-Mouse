import sqlite3
import time
import cv2
import numpy as np
from tkinter import messagebox, Toplevel, Label, Frame, Radiobutton, Scale, Checkbutton, Button, StringVar, DoubleVar, BooleanVar
from pynput.keyboard import Controller
from handTracker import HandTracker
from keys import Key
import json
import threading

class EnhancedVirtualKeyboard:
    def __init__(self, username):
        self.username = username
        self.keyboard = Controller()
        self.tracker = HandTracker(detectionCon=0.8)
        
        # UI State
        self.show = True
        self.previous_click = 0
        self.clicked_x, self.clicked_y = 0, 0
        self.mouse_x, self.mouse_y = 0, 0
        
        # Text and prediction
        self.current_text = ""
        self.predicted_words = []
        self.word_history = []
        
        # Settings
        self.settings = self.load_settings()
        self.theme = self.settings.get('theme', 'dark')
        self.sensitivity = self.settings.get('sensitivity', 0.04)
        self.click_delay = self.settings.get('click_delay', 0.3)
        
        # Database
        self.init_database()
        
        # Camera setup
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise Exception("Could not open webcam")
            
        # Get frame dimensions
        ret, frame_test = self.cap.read()
        if not ret:
            raise Exception("Could not read frame")
            
        self.frame_height, self.frame_width, _ = frame_test.shape
        
        # Initialize keyboard layout
        self.setup_keyboard_layout()
        
        # Word prediction
        self.load_word_dictionary()
        
    def init_database(self):
        self.conn = sqlite3.connect('virtual_keyboard_data.db')
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS typed_text (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                text_content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                settings_json TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        
    def load_settings(self):
        try:
            self.cursor.execute("SELECT settings_json FROM user_settings WHERE username = ?", (self.username,))
            result = self.cursor.fetchone()
            if result:
                return json.loads(result[0])
        except:
            pass
        return {
            'theme': 'dark',
            'sensitivity': 0.04,
            'click_delay': 0.3,
            'show_predictions': True,
            'auto_save': True
        }
        
    def save_settings(self):
        try:
            settings_json = json.dumps(self.settings)
            self.cursor.execute('''
                INSERT OR REPLACE INTO user_settings (username, settings_json)
                VALUES (?, ?)
            ''', (self.username, settings_json))
            self.conn.commit()
        except Exception as e:
            print(f"Error saving settings: {e}")
            
    def setup_keyboard_layout(self):
        # Dynamic keyboard sizing
        total_keyboard_width = int(self.frame_width * 0.9)
        self.key_width = (total_keyboard_width - 9 * 5) // 10
        self.key_height = int(self.frame_height * 0.09)
        self.start_x = (self.frame_width - (self.key_width * 10 + 9 * 5)) // 2
        self.start_y = int(self.frame_height * 0.55)
        
        # Create keys
        self.keys = []
        letters = list("QWERTYUIOPASDFGHJKLZXCVBNM")
        
        # First row (Q-P)
        for i, letter in enumerate(letters[:10]):
            self.keys.append(Key(self.start_x + i * (self.key_width + 5), 
                               self.start_y, self.key_width, self.key_height, letter))
        
        # Second row (A-L)
        for i, letter in enumerate(letters[10:19]):
            self.keys.append(Key(self.start_x + (i) * (self.key_width + 5) + self.key_width // 2, 
                               self.start_y + self.key_height + 5, 
                               self.key_width, self.key_height, letter))
        
        # Third row (Z-M)
        for i, letter in enumerate(letters[19:]):
            self.keys.append(Key(self.start_x + (i) * (self.key_width + 5) + self.key_width, 
                               self.start_y + 2 * self.key_height + 10, 
                               self.key_width, self.key_height, letter))
        
        # Special keys
        self.keys.append(Key(self.start_x + 2 * self.key_width + 15, 
                           self.start_y + 3 * self.key_height + 15, 
                           6 * self.key_width, self.key_height, "Space"))
        self.keys.append(Key(self.start_x + 9 * self.key_width + 40, 
                           self.start_y + 2 * self.key_height + 10, 
                           self.key_width, self.key_height, "clr"))
        self.keys.append(Key(self.start_x + 8 * self.key_width + 35, 
                           self.start_y + 3 * self.key_height + 15, 
                           2 * self.key_width + 5, self.key_height, "<--"))
        
        # Control keys
        self.show_key = Key(self.frame_width - 120, 5, 80, 50, 'Show')
        self.exit_key = Key(self.frame_width - 120, 65, 80, 50, 'Exit')
        self.settings_key = Key(self.frame_width - 120, 125, 80, 50, '⚙️')
        
        # Text display area
        self.text_box = Key(self.start_x, self.start_y - self.key_height - 5, 
                           10 * self.key_width + 9 * 5, self.key_height, '')
        
        # Prediction area
        self.prediction_box = Key(self.start_x, self.start_y - 2 * self.key_height - 10, 
                                 10 * self.key_width + 9 * 5, self.key_height // 2, '')
        
    def load_word_dictionary(self):
        # Simple word dictionary for predictions
        self.word_dict = [
            "hello", "world", "the", "and", "you", "are", "is", "in", "to", "of",
            "a", "that", "it", "with", "he", "was", "for", "on", "as", "his",
            "they", "at", "be", "this", "have", "from", "or", "one", "had", "by",
            "word", "but", "not", "what", "all", "were", "we", "when", "your", "can",
            "said", "there", "use", "an", "each", "which", "she", "do", "how", "their",
            "if", "will", "up", "other", "about", "out", "many", "then", "them", "these",
            "so", "some", "her", "would", "make", "like", "into", "him", "time", "two",
            "more", "go", "no", "way", "could", "my", "than", "first", "been", "call",
            "who", "its", "now", "find", "long", "down", "day", "did", "get", "come",
            "made", "may", "part", "over", "new", "sound", "take", "only", "little", "work",
            "know", "place", "year", "live", "me", "back", "give", "most", "very", "after",
            "thing", "our", "just", "name", "good", "sentence", "man", "think", "say", "great",
            "where", "help", "through", "much", "before", "line", "right", "too", "mean", "old",
            "any", "same", "tell", "boy", "follow", "came", "want", "show", "also", "around",
            "form", "three", "small", "set", "put", "end", "does", "another", "well", "large",
            "must", "big", "even", "such", "because", "turn", "here", "why", "ask", "went",
            "men", "read", "need", "land", "different", "home", "us", "move", "try", "kind",
            "hand", "picture", "again", "change", "off", "play", "spell", "air", "away", "animal",
            "house", "point", "page", "letter", "mother", "answer", "found", "study", "still", "learn",
            "should", "America", "world", "high", "every", "near", "add", "food", "between", "own",
            "below", "country", "plant", "last", "school", "father", "keep", "tree", "never", "start",
            "city", "earth", "eye", "light", "thought", "head", "under", "story", "saw", "left",
            "don't", "few", "while", "along", "might", "close", "something", "seem", "next", "hard",
            "open", "example", "begin", "life", "always", "those", "both", "paper", "together", "got",
            "group", "often", "run", "important", "until", "children", "side", "feet", "car", "mile",
            "night", "walk", "white", "sea", "began", "grow", "took", "river", "four", "carry", "state",
            "once", "book", "hear", "stop", "without", "second", "late", "miss", "idea", "enough", "eat",
            "face", "watch", "far", "Indian", "real", "almost", "let", "above", "girl", "sometimes", "mountain",
            "cut", "young", "talk", "soon", "list", "song", "being", "leave", "family", "it's"
        ]
        
    def get_color_theme(self):
        if self.theme == 'dark':
            return {
                'bg': (20, 20, 20),
                'key_bg': (40, 40, 40),
                'key_hover': (60, 60, 60),
                'text': (255, 255, 255),
                'accent': (0, 255, 255),
                'success': (0, 255, 0),
                'warning': (255, 165, 0),
                'error': (255, 0, 0)
            }
        else:  # light theme
            return {
                'bg': (240, 240, 240),
                'key_bg': (255, 255, 255),
                'key_hover': (220, 220, 220),
                'text': (0, 0, 0),
                'accent': (0, 150, 255),
                'success': (0, 200, 0),
                'warning': (255, 140, 0),
                'error': (255, 0, 0)
            }
            
    def predict_words(self, partial_word):
        if not partial_word or len(partial_word) < 2:
            return []
            
        partial_lower = partial_word.lower()
        predictions = []
        
        for word in self.word_dict:
            if word.startswith(partial_lower) and word != partial_lower:
                predictions.append(word)
                if len(predictions) >= 3:  # Limit to 3 predictions
                    break
                    
        return predictions
        
    def save_text_to_database(self, text):
        try:
            self.cursor.execute("""
                INSERT INTO typed_text (username, text_content) 
                VALUES (?, ?)
            """, (self.username, text))
            self.conn.commit()
        except Exception as e:
            print(f"Error saving text: {e}")
            
    def process_gesture(self, lm_list):
        if not lm_list:
            return False, 0, 0
            
        # Get index and thumb positions
        index_x, index_y = lm_list[8][1], lm_list[8][2]
        thumb_x, thumb_y = lm_list[4][1], lm_list[4][2]
        
        # Check if fingers are touching (normalized distance)
        h_img, w_img, _ = self.current_frame.shape
        ix_n, iy_n = index_x / w_img, index_y / h_img
        tx_n, ty_n = thumb_x / w_img, thumb_y / h_img
        
        fingers_touching = (abs(ix_n - tx_n) < self.sensitivity and 
                          abs(iy_n - ty_n) < self.sensitivity)
        
        return fingers_touching, index_x, index_y
        
    def handle_key_press(self, key):
        current_time = time.time()
        
        if key.text == '<--':
            self.current_text = self.current_text[:-1] if self.current_text else ""
        elif key.text == 'clr':
            self.current_text = ""
        elif key.text == "Space":
            self.current_text += " "
        elif len(self.current_text) < 100:  # Limit text length
            self.current_text += key.text
            self.keyboard.press(key.text)
            
        # Update predictions
        if self.settings.get('show_predictions', True):
            words = self.current_text.split()
            if words:
                last_word = words[-1]
                self.predicted_words = self.predict_words(last_word)
                
        # Save to database if auto-save is enabled
        if self.settings.get('auto_save', True) and key.text not in ['<--', 'clr']:
            self.save_text_to_database(self.current_text)
            
        return current_time
        
    def draw_enhanced_ui(self, frame):
        colors = self.get_color_theme()
        
        # Draw background overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (self.frame_width, self.frame_height), 
                     colors['bg'], -1)
        frame = cv2.addWeighted(frame, 0.7, overlay, 0.3, 0)
        
        # Draw control keys
        self.show_key.text = "Hide" if self.show else "Show"
        self.show_key.drawKey(frame, colors['key_bg'], colors['text'], 0.8)
        self.exit_key.drawKey(frame, colors['key_bg'], colors['text'], 0.8)
        self.settings_key.drawKey(frame, colors['key_bg'], colors['text'], 0.8)
        
        if self.show:
            # Draw text display area
            self.text_box.text = self.current_text
            self.text_box.drawKey(frame, colors['key_bg'], colors['text'], 0.9, 
                                text_to_display=self.current_text)
            
            # Draw prediction area
            if self.predicted_words and self.settings.get('show_predictions', True):
                prediction_text = " | ".join(self.predicted_words)
                self.prediction_box.text = prediction_text
                self.prediction_box.drawKey(frame, colors['key_hover'], colors['accent'], 0.7,
                                          text_to_display=prediction_text)
            
            # Draw keyboard keys
            for key in self.keys:
                # Check if key is being hovered
                is_hovered = (key.isOver(self.mouse_x, self.mouse_y) or 
                            key.isOver(self.clicked_x, self.clicked_y))
                
                alpha = 0.9 if is_hovered else 0.7
                bg_color = colors['key_hover'] if is_hovered else colors['key_bg']
                
                key.drawKey(frame, bg_color, colors['text'], alpha)
                
        return frame
        
    def run(self):
        print(f"Starting Enhanced Virtual Keyboard for {self.username}")
        messagebox.showinfo("Enhanced Keyboard", 
                          f"Welcome, {self.username}!\n\n"
                          "Features:\n"
                          "• Word prediction\n"
                          "• Multiple themes\n"
                          "• Gesture sensitivity\n"
                          "• Auto-save functionality")
        
        # Set up full screen display
        cv2.namedWindow('Enhanced Virtual Keyboard', cv2.WND_PROP_FULLSCREEN)
        cv2.setWindowProperty('Enhanced Virtual Keyboard', cv2.WND_PROP_FULLSCREEN, 
                            cv2.WINDOW_FULLSCREEN)
        
        def mouse_callback(event, x, y, flags, param):
            if event == cv2.EVENT_MOUSEMOVE:
                self.mouse_x, self.mouse_y = x, y
            elif event == cv2.EVENT_LBUTTONDOWN:
                self.clicked_x, self.clicked_y = x, y
                
        cv2.setMouseCallback('Enhanced Virtual Keyboard', mouse_callback)
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
                
            self.current_frame = cv2.flip(frame, 1)
            self.current_frame = self.tracker.findHands(self.current_frame)
            lm_list = self.tracker.getPostion(self.current_frame, draw=True)
            
            current_time = time.time()
            
            # Process gestures
            fingers_touching, index_x, index_y = self.process_gesture(lm_list)
            
            # Handle key interactions
            if fingers_touching and (current_time - self.previous_click > self.click_delay):
                # Check control keys first
                if self.show_key.isOver(index_x, index_y):
                    self.show = not self.show
                    self.previous_click = current_time
                elif self.exit_key.isOver(index_x, index_y):
                    break
                elif self.settings_key.isOver(index_x, index_y):
                    self.open_settings()
                    self.previous_click = current_time
                else:
                    # Check regular keys
                    for key in self.keys:
                        if key.isOver(index_x, index_y):
                            self.previous_click = self.handle_key_press(key)
                            break
                            
            # Handle mouse clicks
            if (current_time - self.previous_click > self.click_delay):
                if self.show_key.isOver(self.clicked_x, self.clicked_y):
                    self.show = not self.show
                    self.previous_click = current_time
                    self.clicked_x, self.clicked_y = 0, 0
                elif self.exit_key.isOver(self.clicked_x, self.clicked_y):
                    break
                elif self.settings_key.isOver(self.clicked_x, self.clicked_y):
                    self.open_settings()
                    self.previous_click = current_time
                    self.clicked_x, self.clicked_y = 0, 0
                    
            # Draw enhanced UI
            frame = self.draw_enhanced_ui(self.current_frame)
            
            cv2.imshow('Enhanced Virtual Keyboard', frame)
            
            if cv2.waitKey(1) == ord('q'):
                break
                
        self.cleanup()
        
    def open_settings(self):
        # Create settings window
        settings_window = Toplevel()
        settings_window.title("Keyboard Settings")
        settings_window.geometry("400x500")
        settings_window.configure(bg='#1a1a1a')
        
        # Theme selection
        Label(settings_window, text="Theme:", font=('Segoe UI', 12, 'bold'),
               bg='#1a1a1a', fg='white').pack(pady=10)
        
        theme_var = StringVar(value=self.theme)
        theme_frame = Frame(settings_window, bg='#1a1a1a')
        theme_frame.pack()
        
        Radiobutton(theme_frame, text="Dark", variable=theme_var, value="dark",
                      bg='#1a1a1a', fg='white', selectcolor='#333333').pack(side='left', padx=10)
        Radiobutton(theme_frame, text="Light", variable=theme_var, value="light",
                      bg='#1a1a1a', fg='white', selectcolor='#333333').pack(side='left', padx=10)
        
        # Sensitivity slider
        Label(settings_window, text="Gesture Sensitivity:", font=('Segoe UI', 12, 'bold'),
               bg='#1a1a1a', fg='white').pack(pady=10)
        
        sensitivity_var = DoubleVar(value=self.sensitivity)
        sensitivity_scale = Scale(settings_window, from_=0.01, to=0.1, 
                                   variable=sensitivity_var, orient='horizontal',
                                   bg='#1a1a1a', fg='white', highlightbackground='#1a1a1a')
        sensitivity_scale.pack(pady=5)
        
        # Checkboxes
        show_predictions_var = BooleanVar(value=self.settings.get('show_predictions', True))
        Checkbutton(settings_window, text="Show Word Predictions", 
                      variable=show_predictions_var, bg='#1a1a1a', fg='white',
                      selectcolor='#333333').pack(pady=5)
        
        auto_save_var = BooleanVar(value=self.settings.get('auto_save', True))
        Checkbutton(settings_window, text="Auto-save Text", 
                      variable=auto_save_var, bg='#1a1a1a', fg='white',
                      selectcolor='#333333').pack(pady=5)
        
        # Save button
        def save_settings():
            self.theme = theme_var.get()
            self.sensitivity = sensitivity_var.get()
            self.settings.update({
                'theme': self.theme,
                'sensitivity': self.sensitivity,
                'show_predictions': show_predictions_var.get(),
                'auto_save': auto_save_var.get()
            })
            self.save_settings()
            settings_window.destroy()
            messagebox.showinfo("Settings", "Settings saved successfully!")
            
        Button(settings_window, text="Save Settings", command=save_settings,
                 bg='#4CAF50', fg='white', font=('Segoe UI', 12, 'bold'),
                 relief='flat', padx=20, pady=10).pack(pady=20)
        
    def cleanup(self):
        self.cap.release()
        cv2.destroyAllWindows()
        self.conn.close()
        print("Enhanced Virtual Keyboard closed.")

def run_enhanced_virtual_keyboard_app(username):
    try:
        keyboard = EnhancedVirtualKeyboard(username)
        keyboard.run()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to start Enhanced Virtual Keyboard: {str(e)}")

if __name__ == "__main__":
    run_enhanced_virtual_keyboard_app("TestUser") 