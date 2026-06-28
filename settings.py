import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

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
                'auto_save': True
            },
            'mouse': {
                'sensitivity': 1.0,
                'smoothing': 0.5,
                'click_delay': 0.5,
                'scroll_sensitivity': 300
            },
            'ui': {
                'window_size': 'fullscreen',
                'show_fps': False,
                'animations': True
            }
        }
        self.current_settings = self.load_settings()
        
    def load_settings(self):
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, 'r') as f:
                    settings = json.load(f)
                    return self.merge_settings(self.default_settings, settings)
            else:
                return self.default_settings.copy()
        except Exception as e:
            print(f"Error loading settings: {e}")
            return self.default_settings.copy()
    
    def save_settings(self):
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(self.current_settings, f, indent=4)
            return True
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def merge_settings(self, default, user):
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
        try:
            return self.current_settings[category][key]
        except KeyError:
            return self.default_settings[category][key]
    
    def set_setting(self, category, key, value):
        if category not in self.current_settings:
            self.current_settings[category] = {}
        self.current_settings[category][key] = value
    
    def create_settings_window(self, parent=None):
        if parent:
            settings_window = tk.Toplevel(parent)
        else:
            settings_window = tk.Tk()
            
        settings_window.title(f"Settings - {self.username}")
        settings_window.geometry("600x500")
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
        
        # Create bottom buttons
        self.create_bottom_buttons(settings_window)
        
        return settings_window
    
    def create_general_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="General")
        
        # Theme selection
        theme_frame = ttk.LabelFrame(frame, text="Theme", padding=10)
        theme_frame.pack(fill='x', padx=10, pady=5)
        
        theme_var = tk.StringVar(value=self.get_setting('theme', 'theme'))
        themes = [('Dark', 'dark'), ('Light', 'light')]
        
        for text, value in themes:
            ttk.Radiobutton(theme_frame, text=text, variable=theme_var, value=value).pack(anchor='w')
        
        # Window size
        size_frame = ttk.LabelFrame(frame, text="Window Size", padding=10)
        size_frame.pack(fill='x', padx=10, pady=5)
        
        size_var = tk.StringVar(value=self.get_setting('ui', 'window_size'))
        sizes = [('Fullscreen', 'fullscreen'), ('Maximized', 'maximized')]
        
        for text, value in sizes:
            ttk.Radiobutton(size_frame, text=text, variable=size_var, value=value).pack(anchor='w')
        
        # Store variables
        frame.theme_var = theme_var
        frame.size_var = size_var
    
    def create_keyboard_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Keyboard")
        
        # Sensitivity
        sens_frame = ttk.LabelFrame(frame, text="Gesture Sensitivity", padding=10)
        sens_frame.pack(fill='x', padx=10, pady=5)
        
        sens_var = tk.DoubleVar(value=self.get_setting('keyboard', 'sensitivity'))
        sens_scale = ttk.Scale(sens_frame, from_=0.01, to=0.1, variable=sens_var, orient='horizontal')
        sens_scale.pack(fill='x')
        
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
        
        # Store variables
        frame.sens_var = sens_var
        frame.delay_var = delay_var
        frame.predictions_var = predictions_var
        frame.autosave_var = autosave_var
    
    def create_mouse_tab(self, notebook):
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
        
        # Store variables
        frame.sens_var = sens_var
        frame.smooth_var = smooth_var
        frame.scroll_var = scroll_var
    
    def create_bottom_buttons(self, parent):
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill='x', padx=10, pady=10)
        
        # Save button
        ttk.Button(button_frame, text="Save Settings", 
                  command=lambda: self.save_all_settings(parent)).pack(side='right', padx=5)
        
        # Cancel button
        ttk.Button(button_frame, text="Cancel", 
                  command=parent.destroy).pack(side='right', padx=5)
    
    def save_all_settings(self, parent):
        try:
            notebook = parent.winfo_children()[0]
            
            for tab in notebook.tabs():
                tab_widget = notebook.nametowidget(tab)
                tab_name = notebook.tab(tab, "text").lower()
                
                if tab_name == "general":
                    self.set_setting('theme', 'theme', tab_widget.theme_var.get())
                    self.set_setting('ui', 'window_size', tab_widget.size_var.get())
                    
                elif tab_name == "keyboard":
                    self.set_setting('keyboard', 'sensitivity', tab_widget.sens_var.get())
                    self.set_setting('keyboard', 'click_delay', tab_widget.delay_var.get())
                    self.set_setting('keyboard', 'show_predictions', tab_widget.predictions_var.get())
                    self.set_setting('keyboard', 'auto_save', tab_widget.autosave_var.get())
                    
                elif tab_name == "mouse":
                    self.set_setting('mouse', 'sensitivity', tab_widget.sens_var.get())
                    self.set_setting('mouse', 'smoothing', tab_widget.smooth_var.get())
                    self.set_setting('mouse', 'scroll_sensitivity', tab_widget.scroll_var.get())
            
            if self.save_settings():
                messagebox.showinfo("Success", "Settings saved successfully!")
                parent.destroy()
            else:
                messagebox.showerror("Error", "Failed to save settings!")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error saving settings: {str(e)}")

def show_settings(username, parent=None):
    """Convenience function to show settings window"""
    try:
        settings_manager = SettingsManager(username)
        return settings_manager.create_settings_window(parent)
    except Exception as e:
        messagebox.showerror("Settings Error", f"Failed to open settings: {str(e)}")
        return None

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    
    settings_window = show_settings("TestUser")
    if settings_window:
        settings_window.mainloop() 