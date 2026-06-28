import tkinter as tk
from tkinter import ttk, messagebox, colorchooser
import json
import sqlite3
import os
from PIL import Image, ImageTk

class SettingsManager:
    def __init__(self, username):
        self.username = username
        self.settings_file = f"settings_{username}.json"
        self.default_settings = {
            'theme': 'dark',
            'keyboard': {
                'sensitivity': 0.04,
                'click_delay': 0.3,
                'show_predictions': True,
                'auto_save': True,
                'key_size': 'medium',
                'keyboard_layout': 'qwerty',
                'sound_enabled': False,
                'haptic_feedback': False
            },
            'mouse': {
                'sensitivity': 1.0,
                'smoothing': 0.5,
                'click_delay': 0.5,
                'scroll_sensitivity': 300,
                'show_cursor': True,
                'cursor_size': 'medium'
            },
            'gestures': {
                'detection_confidence': 0.7,
                'tracking_confidence': 0.5,
                'max_hands': 2,
                'gesture_history_size': 5,
                'enable_gesture_commands': True
            },
            'ui': {
                'window_size': 'fullscreen',
                'show_fps': False,
                'show_debug_info': False,
                'language': 'english',
                'font_size': 'medium',
                'animations': True
            },
            'accessibility': {
                'high_contrast': False,
                'large_text': False,
                'screen_reader': False,
                'voice_commands': False,
                'slow_motion': False
            },
            'performance': {
                'camera_resolution': '720p',
                'frame_rate': 30,
                'quality': 'balanced',
                'background_processing': True
            }
        }
        self.current_settings = self.load_settings()
        
    def load_settings(self):
        """Load settings from file or create default"""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                    # Merge with defaults to ensure all settings exist
                    return self.merge_settings(self.default_settings, settings)
            else:
                return self.default_settings.copy()
        except Exception as e:
            print(f"Error loading settings: {e}")
            return self.default_settings.copy()
    
    def save_settings(self):
        """Save settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.current_settings, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def merge_settings(self, default, user):
        """Merge user settings with defaults"""
        merged = default.copy()
        for category, settings in user.items():
            if category in merged:
                if isinstance(settings, dict):
                    merged[category].update(settings)
                else:
                    merged[category] = settings
            else:
                merged[category] = settings
        return merged
    
    def get_setting(self, category, key):
        """Get a specific setting value"""
        try:
            return self.current_settings[category][key]
        except KeyError:
            return self.default_settings[category][key]
    
    def set_setting(self, category, key, value):
        """Set a specific setting value"""
        if category not in self.current_settings:
            self.current_settings[category] = {}
        self.current_settings[category][key] = value
    
    def reset_to_defaults(self):
        """Reset all settings to defaults"""
        self.current_settings = self.default_settings.copy()
        self.save_settings()
        messagebox.showinfo("Settings Reset", "All settings have been reset to defaults.")
    
    def create_settings_window(self, parent=None):
        """Create and show the settings window"""
        if parent:
            settings_window = tk.Toplevel(parent)
        else:
            settings_window = tk.Tk()
            
        settings_window.title(f"Settings - {self.username}")
        settings_window.geometry("800x600")
        settings_window.configure(bg='#1a1a1a')
        
        # Make window resizable
        settings_window.resizable(True, True)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(settings_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_general_tab(notebook)
        self.create_keyboard_tab(notebook)
        self.create_mouse_tab(notebook)
        self.create_gestures_tab(notebook)
        self.create_ui_tab(notebook)
        self.create_accessibility_tab(notebook)
        self.create_performance_tab(notebook)
        
        # Create bottom buttons
        self.create_bottom_buttons(settings_window)
        
        return settings_window
    
    def create_general_tab(self, notebook):
        """Create general settings tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="General")
        
        # Theme selection
        theme_frame = ttk.LabelFrame(frame, text="Theme", padding=10)
        theme_frame.pack(fill='x', padx=10, pady=5)
        
        theme_var = tk.StringVar(value=self.get_setting('theme', 'theme'))
        themes = [('Dark', 'dark'), ('Light', 'light'), ('Blue', 'blue'), ('Green', 'green')]
        
        for text, value in themes:
            ttk.Radiobutton(theme_frame, text=text, variable=theme_var, value=value).pack(anchor='w')
        
        # Language selection
        lang_frame = ttk.LabelFrame(frame, text="Language", padding=10)
        lang_frame.pack(fill='x', padx=10, pady=5)
        
        lang_var = tk.StringVar(value=self.get_setting('ui', 'language'))
        languages = [('English', 'english'), ('Spanish', 'spanish'), ('French', 'french')]
        
        for text, value in languages:
            ttk.Radiobutton(lang_frame, text=text, variable=lang_var, value=value).pack(anchor='w')
        
        # Store variables for later access
        frame.theme_var = theme_var
        frame.lang_var = lang_var
    
    def create_keyboard_tab(self, notebook):
        """Create keyboard settings tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Keyboard")
        
        # Sensitivity
        sens_frame = ttk.LabelFrame(frame, text="Gesture Sensitivity", padding=10)
        sens_frame.pack(fill='x', padx=10, pady=5)
        
        sens_var = tk.DoubleVar(value=self.get_setting('keyboard', 'sensitivity'))
        sens_scale = ttk.Scale(sens_frame, from_=0.01, to=0.1, variable=sens_var, orient='horizontal')
        sens_scale.pack(fill='x')
        ttk.Label(sens_frame, text="Lower = More sensitive").pack()
        
        # Click delay
        delay_frame = ttk.LabelFrame(frame, text="Click Delay (seconds)", padding=10)
        delay_frame.pack(fill='x', padx=10, pady=5)
        
        delay_var = tk.DoubleVar(value=self.get_setting('keyboard', 'click_delay'))
        delay_scale = ttk.Scale(delay_frame, from_=0.1, to=1.0, variable=delay_var, orient='horizontal')
        delay_scale.pack(fill='x')
        
        # Checkboxes
        check_frame = ttk.LabelFrame(frame, text="Features", padding=10)
        check_frame.pack(fill='x', padx=10, pady=5)
        
        predictions_var = tk.BooleanVar(value=self.get_setting('keyboard', 'show_predictions'))
        ttk.Checkbutton(check_frame, text="Show word predictions", variable=predictions_var).pack(anchor='w')
        
        autosave_var = tk.BooleanVar(value=self.get_setting('keyboard', 'auto_save'))
        ttk.Checkbutton(check_frame, text="Auto-save typed text", variable=autosave_var).pack(anchor='w')
        
        sound_var = tk.BooleanVar(value=self.get_setting('keyboard', 'sound_enabled'))
        ttk.Checkbutton(check_frame, text="Enable key sounds", variable=sound_var).pack(anchor='w')
        
        # Store variables
        frame.sens_var = sens_var
        frame.delay_var = delay_var
        frame.predictions_var = predictions_var
        frame.autosave_var = autosave_var
        frame.sound_var = sound_var
    
    def create_mouse_tab(self, notebook):
        """Create mouse settings tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Mouse")
        
        # Mouse sensitivity
        sens_frame = ttk.LabelFrame(frame, text="Mouse Sensitivity", padding=10)
        sens_frame.pack(fill='x', padx=10, pady=5)
        
        sens_var = tk.DoubleVar(value=self.get_setting('mouse', 'sensitivity'))
        sens_scale = ttk.Scale(sens_frame, from_=0.5, to=2.0, variable=sens_var, orient='horizontal')
        sens_scale.pack(fill='x')
        
        # Smoothing
        smooth_frame = ttk.LabelFrame(frame, text="Cursor Smoothing", padding=10)
        smooth_frame.pack(fill='x', padx=10, pady=5)
        
        smooth_var = tk.DoubleVar(value=self.get_setting('mouse', 'smoothing'))
        smooth_scale = ttk.Scale(smooth_frame, from_=0.0, to=1.0, variable=smooth_var, orient='horizontal')
        smooth_scale.pack(fill='x')
        
        # Scroll sensitivity
        scroll_frame = ttk.LabelFrame(frame, text="Scroll Sensitivity", padding=10)
        scroll_frame.pack(fill='x', padx=10, pady=5)
        
        scroll_var = tk.IntVar(value=self.get_setting('mouse', 'scroll_sensitivity'))
        scroll_scale = ttk.Scale(scroll_frame, from_=100, to=500, variable=scroll_var, orient='horizontal')
        scroll_scale.pack(fill='x')
        
        # Checkboxes
        check_frame = ttk.LabelFrame(frame, text="Display", padding=10)
        check_frame.pack(fill='x', padx=10, pady=5)
        
        cursor_var = tk.BooleanVar(value=self.get_setting('mouse', 'show_cursor'))
        ttk.Checkbutton(check_frame, text="Show virtual cursor", variable=cursor_var).pack(anchor='w')
        
        # Store variables
        frame.sens_var = sens_var
        frame.smooth_var = smooth_var
        frame.scroll_var = scroll_var
        frame.cursor_var = cursor_var
    
    def create_gestures_tab(self, notebook):
        """Create gesture settings tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Gestures")
        
        # Detection confidence
        conf_frame = ttk.LabelFrame(frame, text="Detection Confidence", padding=10)
        conf_frame.pack(fill='x', padx=10, pady=5)
        
        conf_var = tk.DoubleVar(value=self.get_setting('gestures', 'detection_confidence'))
        conf_scale = ttk.Scale(conf_frame, from_=0.5, to=1.0, variable=conf_var, orient='horizontal')
        conf_scale.pack(fill='x')
        
        # Max hands
        hands_frame = ttk.LabelFrame(frame, text="Maximum Hands", padding=10)
        hands_frame.pack(fill='x', padx=10, pady=5)
        
        hands_var = tk.IntVar(value=self.get_setting('gestures', 'max_hands'))
        for i in range(1, 3):
            ttk.Radiobutton(hands_frame, text=f"{i} hand{'s' if i > 1 else ''}", 
                           variable=hands_var, value=i).pack(anchor='w')
        
        # Gesture history
        hist_frame = ttk.LabelFrame(frame, text="Gesture History Size", padding=10)
        hist_frame.pack(fill='x', padx=10, pady=5)
        
        hist_var = tk.IntVar(value=self.get_setting('gestures', 'gesture_history_size'))
        hist_scale = ttk.Scale(hist_frame, from_=3, to=10, variable=hist_var, orient='horizontal')
        hist_scale.pack(fill='x')
        
        # Checkboxes
        check_frame = ttk.LabelFrame(frame, text="Features", padding=10)
        check_frame.pack(fill='x', padx=10, pady=5)
        
        commands_var = tk.BooleanVar(value=self.get_setting('gestures', 'enable_gesture_commands'))
        ttk.Checkbutton(check_frame, text="Enable gesture commands", variable=commands_var).pack(anchor='w')
        
        # Store variables
        frame.conf_var = conf_var
        frame.hands_var = hands_var
        frame.hist_var = hist_var
        frame.commands_var = commands_var
    
    def create_ui_tab(self, notebook):
        """Create UI settings tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Interface")
        
        # Window size
        size_frame = ttk.LabelFrame(frame, text="Window Size", padding=10)
        size_frame.pack(fill='x', padx=10, pady=5)
        
        size_var = tk.StringVar(value=self.get_setting('ui', 'window_size'))
        sizes = [('Fullscreen', 'fullscreen'), ('Maximized', 'maximized'), ('Custom', 'custom')]
        
        for text, value in sizes:
            ttk.Radiobutton(size_frame, text=text, variable=size_var, value=value).pack(anchor='w')
        
        # Font size
        font_frame = ttk.LabelFrame(frame, text="Font Size", padding=10)
        font_frame.pack(fill='x', padx=10, pady=5)
        
        font_var = tk.StringVar(value=self.get_setting('ui', 'font_size'))
        fonts = [('Small', 'small'), ('Medium', 'medium'), ('Large', 'large')]
        
        for text, value in fonts:
            ttk.Radiobutton(font_frame, text=text, variable=font_var, value=value).pack(anchor='w')
        
        # Checkboxes
        check_frame = ttk.LabelFrame(frame, text="Display Options", padding=10)
        check_frame.pack(fill='x', padx=10, pady=5)
        
        fps_var = tk.BooleanVar(value=self.get_setting('ui', 'show_fps'))
        ttk.Checkbutton(check_frame, text="Show FPS counter", variable=fps_var).pack(anchor='w')
        
        debug_var = tk.BooleanVar(value=self.get_setting('ui', 'show_debug_info'))
        ttk.Checkbutton(check_frame, text="Show debug information", variable=debug_var).pack(anchor='w')
        
        anim_var = tk.BooleanVar(value=self.get_setting('ui', 'animations'))
        ttk.Checkbutton(check_frame, text="Enable animations", variable=anim_var).pack(anchor='w')
        
        # Store variables
        frame.size_var = size_var
        frame.font_var = font_var
        frame.fps_var = fps_var
        frame.debug_var = debug_var
        frame.anim_var = anim_var
    
    def create_accessibility_tab(self, notebook):
        """Create accessibility settings tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Accessibility")
        
        # Checkboxes
        check_frame = ttk.LabelFrame(frame, text="Accessibility Features", padding=10)
        check_frame.pack(fill='x', padx=10, pady=5)
        
        contrast_var = tk.BooleanVar(value=self.get_setting('accessibility', 'high_contrast'))
        ttk.Checkbutton(check_frame, text="High contrast mode", variable=contrast_var).pack(anchor='w')
        
        large_text_var = tk.BooleanVar(value=self.get_setting('accessibility', 'large_text'))
        ttk.Checkbutton(check_frame, text="Large text", variable=large_text_var).pack(anchor='w')
        
        reader_var = tk.BooleanVar(value=self.get_setting('accessibility', 'screen_reader'))
        ttk.Checkbutton(check_frame, text="Screen reader support", variable=reader_var).pack(anchor='w')
        
        voice_var = tk.BooleanVar(value=self.get_setting('accessibility', 'voice_commands'))
        ttk.Checkbutton(check_frame, text="Voice commands", variable=voice_var).pack(anchor='w')
        
        slow_var = tk.BooleanVar(value=self.get_setting('accessibility', 'slow_motion'))
        ttk.Checkbutton(check_frame, text="Slow motion mode", variable=slow_var).pack(anchor='w')
        
        # Store variables
        frame.contrast_var = contrast_var
        frame.large_text_var = large_text_var
        frame.reader_var = reader_var
        frame.voice_var = voice_var
        frame.slow_var = slow_var
    
    def create_performance_tab(self, notebook):
        """Create performance settings tab"""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Performance")
        
        # Camera resolution
        res_frame = ttk.LabelFrame(frame, text="Camera Resolution", padding=10)
        res_frame.pack(fill='x', padx=10, pady=5)
        
        res_var = tk.StringVar(value=self.get_setting('performance', 'camera_resolution'))
        resolutions = [('480p (Low)', '480p'), ('720p (Medium)', '720p'), ('1080p (High)', '1080p')]
        
        for text, value in resolutions:
            ttk.Radiobutton(res_frame, text=text, variable=res_var, value=value).pack(anchor='w')
        
        # Frame rate
        fps_frame = ttk.LabelFrame(frame, text="Frame Rate", padding=10)
        fps_frame.pack(fill='x', padx=10, pady=5)
        
        fps_var = tk.IntVar(value=self.get_setting('performance', 'frame_rate'))
        fps_scale = ttk.Scale(fps_frame, from_=15, to=60, variable=fps_var, orient='horizontal')
        fps_scale.pack(fill='x')
        
        # Quality setting
        qual_frame = ttk.LabelFrame(frame, text="Quality Setting", padding=10)
        qual_frame.pack(fill='x', padx=10, pady=5)
        
        qual_var = tk.StringVar(value=self.get_setting('performance', 'quality'))
        qualities = [('Performance', 'performance'), ('Balanced', 'balanced'), ('Quality', 'quality')]
        
        for text, value in qualities:
            ttk.Radiobutton(qual_frame, text=text, variable=qual_var, value=value).pack(anchor='w')
        
        # Checkboxes
        check_frame = ttk.LabelFrame(frame, text="Optimization", padding=10)
        check_frame.pack(fill='x', padx=10, pady=5)
        
        bg_var = tk.BooleanVar(value=self.get_setting('performance', 'background_processing'))
        ttk.Checkbutton(check_frame, text="Background processing", variable=bg_var).pack(anchor='w')
        
        # Store variables
        frame.res_var = res_var
        frame.fps_var = fps_var
        frame.qual_var = qual_var
        frame.bg_var = bg_var
    
    def create_bottom_buttons(self, parent):
        """Create bottom buttons for settings window"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill='x', padx=10, pady=10)
        
        # Reset button
        ttk.Button(button_frame, text="Reset to Defaults", 
                  command=self.reset_to_defaults).pack(side='left', padx=5)
        
        # Save button
        ttk.Button(button_frame, text="Save Settings", 
                  command=lambda: self.save_all_settings(parent)).pack(side='right', padx=5)
        
        # Cancel button
        ttk.Button(button_frame, text="Cancel", 
                  command=parent.destroy).pack(side='right', padx=5)
    
    def save_all_settings(self, parent):
        """Save all settings from the UI"""
        try:
            # Get all notebook tabs
            notebook = parent.winfo_children()[0]  # Assuming notebook is the first child
            
            # Save general settings
            for tab in notebook.tabs():
                tab_widget = notebook.nametowidget(tab)
                tab_name = notebook.tab(tab, "text").lower()
                
                if tab_name == "general":
                    self.set_setting('theme', 'theme', tab_widget.theme_var.get())
                    self.set_setting('ui', 'language', tab_widget.lang_var.get())
                    
                elif tab_name == "keyboard":
                    self.set_setting('keyboard', 'sensitivity', tab_widget.sens_var.get())
                    self.set_setting('keyboard', 'click_delay', tab_widget.delay_var.get())
                    self.set_setting('keyboard', 'show_predictions', tab_widget.predictions_var.get())
                    self.set_setting('keyboard', 'auto_save', tab_widget.autosave_var.get())
                    self.set_setting('keyboard', 'sound_enabled', tab_widget.sound_var.get())
                    
                elif tab_name == "mouse":
                    self.set_setting('mouse', 'sensitivity', tab_widget.sens_var.get())
                    self.set_setting('mouse', 'smoothing', tab_widget.smooth_var.get())
                    self.set_setting('mouse', 'scroll_sensitivity', tab_widget.scroll_var.get())
                    self.set_setting('mouse', 'show_cursor', tab_widget.cursor_var.get())
                    
                elif tab_name == "gestures":
                    self.set_setting('gestures', 'detection_confidence', tab_widget.conf_var.get())
                    self.set_setting('gestures', 'max_hands', tab_widget.hands_var.get())
                    self.set_setting('gestures', 'gesture_history_size', tab_widget.hist_var.get())
                    self.set_setting('gestures', 'enable_gesture_commands', tab_widget.commands_var.get())
                    
                elif tab_name == "interface":
                    self.set_setting('ui', 'window_size', tab_widget.size_var.get())
                    self.set_setting('ui', 'font_size', tab_widget.font_var.get())
                    self.set_setting('ui', 'show_fps', tab_widget.fps_var.get())
                    self.set_setting('ui', 'show_debug_info', tab_widget.debug_var.get())
                    self.set_setting('ui', 'animations', tab_widget.anim_var.get())
                    
                elif tab_name == "accessibility":
                    self.set_setting('accessibility', 'high_contrast', tab_widget.contrast_var.get())
                    self.set_setting('accessibility', 'large_text', tab_widget.large_text_var.get())
                    self.set_setting('accessibility', 'screen_reader', tab_widget.reader_var.get())
                    self.set_setting('accessibility', 'voice_commands', tab_widget.voice_var.get())
                    self.set_setting('accessibility', 'slow_motion', tab_widget.slow_var.get())
                    
                elif tab_name == "performance":
                    self.set_setting('performance', 'camera_resolution', tab_widget.res_var.get())
                    self.set_setting('performance', 'frame_rate', tab_widget.fps_var.get())
                    self.set_setting('performance', 'quality', tab_widget.qual_var.get())
                    self.set_setting('performance', 'background_processing', tab_widget.bg_var.get())
            
            # Save to file
            if self.save_settings():
                messagebox.showinfo("Success", "Settings saved successfully!")
                parent.destroy()
            else:
                messagebox.showerror("Error", "Failed to save settings!")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error saving settings: {str(e)}")

def show_settings(username, parent=None):
    """Convenience function to show settings window"""
    settings_manager = SettingsManager(username)
    return settings_manager.create_settings_window(parent)

if __name__ == "__main__":
    # Test the settings manager
    root = tk.Tk()
    root.withdraw()  # Hide the main window
    
    settings_window = show_settings("TestUser")
    settings_window.mainloop() 