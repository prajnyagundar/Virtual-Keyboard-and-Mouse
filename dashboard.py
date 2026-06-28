import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import sqlite3
from datetime import datetime
import threading
import time
from virtual_keyboard import run_virtual_keyboard_app
from virtual_mouse import run_virtual_mouse_app
from database_manager import get_user_statistics, start_user_session, end_user_session, record_keystroke, record_click
from settings import show_settings
from security_monitor import show_security_monitor

class ModernDashboard:
    def __init__(self, master, username):
        self.master = master
        self.username = username
        self.master.title(f"Dashboard - {username}")
        self.master.attributes('-fullscreen', True)
        self.master.configure(bg='#0a0a0a')
        
        # Session tracking
        self.current_session_id = None
        self.session_start_time = None
        self.is_session_active = False
        
        # Real-time tracking
        self.tracking_active = False
        self.session_timer_running = False
        
        # Load user statistics
        self.user_stats = self.get_user_statistics()
        
        # Start session tracking
        self.start_session()
        
        self.setup_ui()
        self.create_animations()
        
        # Start real-time updates
        self.start_real_time_updates()
        
    def setup_ui(self):
        # Main container
        self.main_frame = tk.Frame(self.master, bg='#0a0a0a')
        self.main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header with gradient effect
        self.create_header()
        
        # Stats cards
        self.create_stats_section()
        
        # Main buttons section
        self.create_main_buttons()
        
        # Footer
        self.create_footer()
        
    def create_header(self):
        header_frame = tk.Frame(self.main_frame, bg='#1a1a1a', height=100)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        # Welcome text with gradient effect
        welcome_text = f"Welcome back, {self.username}! 👋"
        welcome_label = tk.Label(header_frame, text=welcome_text, 
                               font=('Segoe UI', 24, 'bold'), 
                               bg='#1a1a1a', fg='#00ff88')
        welcome_label.pack(side='left', padx=30, pady=30)
        
        # Session timer
        self.session_timer_label = tk.Label(header_frame, text="Session: 00:00:00", 
                                          font=('Segoe UI', 14), 
                                          bg='#1a1a1a', fg='#00ff88')
        self.session_timer_label.pack(side='left', padx=30, pady=30)
        
        # Current time
        self.time_label = tk.Label(header_frame, text="", 
                                 font=('Segoe UI', 14), 
                                 bg='#1a1a1a', fg='#888888')
        self.time_label.pack(side='right', padx=30, pady=30)
        self.update_time()
        
        # Logout button
        logout_btn = tk.Button(header_frame, text="🚪 Logout", 
                             font=('Segoe UI', 12, 'bold'),
                             bg='#ff4444', fg='white', 
                             command=self.logout,
                             relief='flat', padx=20, pady=5)
        logout_btn.pack(side='right', padx=(0, 20), pady=30)
        
    def create_stats_section(self):
        stats_frame = tk.Frame(self.main_frame, bg='#0a0a0a')
        stats_frame.pack(fill='x', pady=(0, 30))
        
        # Stats cards
        stats_data = [
            ("🎯 Sessions", str(self.user_stats['sessions']), "#4CAF50"),
            ("⌨️ Keystrokes", str(self.user_stats['keystrokes']), "#2196F3"),
            ("🖱️ Clicks", str(self.user_stats['clicks']), "#FF9800")
        ]
        self.stats_labels = {}
        for i, (title, value, color) in enumerate(stats_data):
            card = tk.Frame(stats_frame, bg='#1a1a1a', relief='flat', bd=0)
            card.pack(side='left', fill='both', expand=True, padx=(0, 15))
            tk.Label(card, text=title, font=('Segoe UI', 12), 
                   bg='#1a1a1a', fg='#888888').pack(pady=(15, 5))
            value_label = tk.Label(card, text=value, font=('Segoe UI', 20, 'bold'), 
                                 bg='#1a1a1a', fg=color)
            value_label.pack(pady=(0, 15))
            self.stats_labels[title] = value_label

        # Add a rating card with clickable stars
        rating_card = tk.Frame(stats_frame, bg='#1a1a1a', relief='flat', bd=0)
        rating_card.pack(side='left', fill='both', expand=True, padx=(0, 15))
        tk.Label(rating_card, text="⭐ Rate Us", font=('Segoe UI', 12), bg='#1a1a1a', fg='#888888').pack(pady=(15, 5))
        self.rating_var = tk.IntVar(value=0)
        self.stars = []
        stars_frame = tk.Frame(rating_card, bg='#1a1a1a')
        stars_frame.pack(pady=(0, 15))
        for i in range(1, 6):
            star = tk.Label(stars_frame, text="☆", font=("Segoe UI", 24), bg='#1a1a1a', fg='#E91E63', cursor="hand2")
            star.pack(side='left', padx=2)
            star.bind("<Button-1>", lambda e, rating=i: self.set_rating(rating))
            self.stars.append(star)
        self.update_stars(0)
        
    def create_main_buttons(self):
        buttons_frame = tk.Frame(self.main_frame, bg='#0a0a0a')
        buttons_frame.pack(fill='both', expand=True, pady=20)
        
        # Title
        tk.Label(buttons_frame, text="Choose Your Interaction Tool", 
               font=('Segoe UI', 18, 'bold'), 
               bg='#0a0a0a', fg='#ffffff').pack(pady=(0, 30))
        
        # Main buttons container
        btn_container = tk.Frame(buttons_frame, bg='#0a0a0a')
        btn_container.pack()
        
        # Virtual Keyboard Button
        keyboard_frame = tk.Frame(btn_container, bg='#1a1a1a', relief='flat', bd=0)
        keyboard_frame.pack(side='left', padx=20, pady=10)
        
        keyboard_btn = tk.Button(keyboard_frame, text="⌨️\nVirtual Keyboard\n\nType with hand gestures", 
                               font=('Segoe UI', 16, 'bold'),
                               bg='#4CAF50', fg='white', 
                               command=self.launch_keyboard,
                               relief='flat', padx=40, pady=30,
                               width=20, height=8)
        keyboard_btn.pack(padx=20, pady=20)
        
        # Virtual Mouse Button
        mouse_frame = tk.Frame(btn_container, bg='#1a1a1a', relief='flat', bd=0)
        mouse_frame.pack(side='left', padx=20, pady=10)
        
        mouse_btn = tk.Button(mouse_frame, text="🖱️\nVirtual Mouse\n\nControl cursor with gestures", 
                            font=('Segoe UI', 16, 'bold'),
                            bg='#2196F3', fg='white', 
                            command=self.launch_mouse,
                            relief='flat', padx=40, pady=30,
                            width=20, height=8)
        mouse_btn.pack(padx=20, pady=20)
        
        # Add hover effects
        self.add_button_hover(keyboard_btn, '#45a049')
        self.add_button_hover(mouse_btn, '#1976D2')
        
    def create_footer(self):
        footer_frame = tk.Frame(self.main_frame, bg='#1a1a1a', height=60)
        footer_frame.pack(fill='x', side='bottom')
        footer_frame.pack_propagate(False)
        
        tk.Label(footer_frame, text="Virtual Interaction Suite v2.0 | Made with ❤️", 
               font=('Segoe UI', 10), 
               bg='#1a1a1a', fg='#888888').pack(side='left', padx=30, pady=20)
        
        # Status indicator
        self.status_label = tk.Label(footer_frame, text="🟢 System Ready", 
                                   font=('Segoe UI', 10), 
                                   bg='#1a1a1a', fg='#00ff88')
        self.status_label.pack(side='right', padx=30, pady=20)
        
    def add_button_hover(self, button, hover_color):
        def on_enter(e):
            button.config(bg=hover_color)
        def on_leave(e):
            # Restore original color based on button text
            if "Keyboard" in button.cget("text"):
                button.config(bg='#4CAF50')
            elif "Mouse" in button.cget("text"):
                button.config(bg='#2196F3')
            else:
                # For other buttons, we'll need to store original color
                pass
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
        
    def darken_color(self, color):
        # Simple color darkening for hover effects
        color_map = {
            "#FF9800": "#F57C00",
            "#9C27B0": "#7B1FA2", 
            "#607D8B": "#455A64",
            "#00BCD4": "#0097A7"
        }
        return color_map.get(color, color)
        
    def create_animations(self):
        # Add entrance animations
        self.main_frame.place_forget()
        self.master.after(100, self.animate_entrance)
        
    def animate_entrance(self):
        self.main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        # Add fade-in effect
        for i in range(10):
            alpha = i / 10
            self.master.after(i * 50, lambda a=alpha: self.set_alpha(a))
            
    def set_alpha(self, alpha):
        # This is a simplified alpha effect
        pass
        
    def update_time(self):
        current_time = datetime.now().strftime("%H:%M:%S")
        self.time_label.config(text=current_time)
        self.master.after(1000, self.update_time)
        
    def start_session(self):
        """Start a new user session"""
        try:
            self.current_session_id = start_user_session(self.username)
            if self.current_session_id:
                self.is_session_active = True
                self.session_start_time = datetime.now()
                self.start_session_timer()
                print(f"Session started for {self.username} with ID: {self.current_session_id}")
            else:
                print("Failed to start session")
        except Exception as e:
            print(f"Error starting session: {e}")
    
    def end_session(self):
        """End the current user session"""
        if self.current_session_id and self.is_session_active:
            try:
                end_user_session(self.current_session_id)
                self.is_session_active = False
                self.session_timer_running = False
                print(f"Session ended for {self.username}")
            except Exception as e:
                print(f"Error ending session: {e}")
    
    def start_session_timer(self):
        """Start the session timer"""
        if not self.session_timer_running and self.is_session_active:
            self.session_timer_running = True
            self.update_session_timer()
    
    def update_session_timer(self):
        """Update the session timer display"""
        if self.session_timer_running and self.session_start_time:
            elapsed = datetime.now() - self.session_start_time
            hours, remainder = divmod(elapsed.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            timer_text = f"Session: {hours:02d}:{minutes:02d}:{seconds:02d}"
            self.session_timer_label.config(text=timer_text)
            self.master.after(1000, self.update_session_timer)
        
    def get_user_statistics(self):
        """Get user statistics from database"""
        try:
            return get_user_statistics(self.username)
        except Exception as e:
            print(f"Error getting user statistics: {e}")
            return {
                'sessions': 0,
                'keystrokes': 0,
                'clicks': 0,
                'rating': 0.0,
                'total_time_seconds': 0,
                'current_session_id': None,
                'session_duration': 0
            }
    
    def start_real_time_updates(self):
        """Start real-time statistics updates"""
        self.tracking_active = True
        self.update_statistics()
    
    def update_statistics(self):
        """Update statistics in real-time"""
        if self.tracking_active:
            try:
                # Get updated statistics
                new_stats = self.get_user_statistics()
                
                # Update display
                self.stats_labels["🎯 Sessions"].config(text=str(new_stats['sessions']))
                self.stats_labels["⌨️ Keystrokes"].config(text=str(new_stats['keystrokes']))
                self.stats_labels["🖱️ Clicks"].config(text=str(new_stats['clicks']))
                
                # Update user_stats for other functions
                self.user_stats = new_stats
                
                # Schedule next update
                self.master.after(5000, self.update_statistics)  # Update every 5 seconds
                
            except Exception as e:
                print(f"Error updating statistics: {e}")
                self.master.after(10000, self.update_statistics)  # Retry after 10 seconds
    
    def record_activity(self, activity_type, **kwargs):
        """Record user activity"""
        try:
            if activity_type == 'keystroke':
                record_keystroke(self.username, self.current_session_id)
            elif activity_type == 'click':
                click_type = kwargs.get('click_type', 'left')
                record_click(self.username, click_type, self.current_session_id)
            
            # Trigger immediate statistics update
            self.update_statistics()
        except Exception as e:
            print(f"Error recording activity: {e}")
            
    def launch_keyboard(self):
        self.status_label.config(text="🟡 Launching Virtual Keyboard...")
        self.master.after(100, lambda: self.run_in_thread(run_virtual_keyboard_app, self.username))
        
    def launch_mouse(self):
        self.status_label.config(text="🟡 Launching Virtual Mouse...")
        self.master.after(100, lambda: self.run_in_thread(run_virtual_mouse_app, self.username))
        
    def run_in_thread(self, func, *args):
        def run():
            try:
                func(*args)
                self.master.after(0, lambda: self.status_label.config(text="🟢 System Ready"))
            except Exception as e:
                self.master.after(0, lambda: self.status_label.config(text="🔴 Error occurred"))
                messagebox.showerror("Error", f"Failed to launch: {str(e)}")
                
        thread = threading.Thread(target=run)
        thread.daemon = True
        thread.start()
        
    def open_settings(self):
        """Open the settings panel"""
        try:
            show_settings(self.username, self.master)
        except Exception as e:
            messagebox.showerror("Settings Error", f"Failed to open settings: {str(e)}")
        
    def open_security_monitor(self):
        """Open the security monitoring panel"""
        try:
            show_security_monitor(self.master)
        except Exception as e:
            messagebox.showerror("Security Monitor Error", f"Failed to open security monitor: {str(e)}")
        
    def open_statistics(self):
        stats_window = tk.Toplevel(self.master)
        stats_window.title("User Statistics")
        stats_window.geometry("500x400")
        stats_window.configure(bg='#1a1a1a')
        
        # Get current statistics
        stats = self.get_user_statistics()
        
        # Create detailed statistics display
        tk.Label(stats_window, text="📊 Your Detailed Statistics", 
               font=('Segoe UI', 18, 'bold'), 
               bg='#1a1a1a', fg='#ffffff').pack(pady=20)
        
        # Statistics frame
        stats_frame = tk.Frame(stats_window, bg='#1a1a1a')
        stats_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Format total time
        total_hours = stats['total_time_seconds'] // 3600
        total_minutes = (stats['total_time_seconds'] % 3600) // 60
        
        stat_items = [
            ("Total Sessions", str(stats['sessions'])),
            ("Total Keystrokes", str(stats['keystrokes'])),
            ("Total Clicks", str(stats['clicks'])),
            ("Total Time", f"{total_hours}h {total_minutes}m"),
            ("Current Rating", f"{stats['rating']:.1f}/5"),
            ("Session Duration", f"{stats['session_duration']}s")
        ]
        
        for i, (label, value) in enumerate(stat_items):
            row_frame = tk.Frame(stats_frame, bg='#1a1a1a')
            row_frame.pack(fill='x', pady=5)
            
            tk.Label(row_frame, text=label, font=('Segoe UI', 12), 
                   bg='#1a1a1a', fg='#888888').pack(side='left')
            tk.Label(row_frame, text=value, font=('Segoe UI', 12, 'bold'), 
                   bg='#1a1a1a', fg='#00ff88').pack(side='right')
                   
    def open_help(self):
        help_text = """
🎯 Virtual Interaction Suite Help

⌨️ Virtual Keyboard:
- Use your index finger to point at keys
- Touch index and thumb to type
- Use "Space" for space, "<--" for backspace
- "clr" clears the text

🖱️ Virtual Mouse:
- Index finger controls cursor
- Index + Thumb = Left Click
- Index + Middle = Right Click
- Ring finger up/down = Scroll

⚙️ Settings:
- Customize sensitivity and themes
- Adjust performance settings
- Configure accessibility options

📊 Statistics:
- Real-time session tracking
- Keystroke and click counting
- Performance metrics

💡 Tips:
- Ensure good lighting
- Keep hand visible to camera
- Practice gestures for better accuracy
- Use settings to personalize experience
        """
        messagebox.showinfo("Help", help_text)
        
    def refresh_dashboard(self):
        """Refresh the dashboard with latest data"""
        try:
            self.user_stats = self.get_user_statistics()
            self.update_statistics()
            self.status_label.config(text="🟢 Dashboard Refreshed")
            messagebox.showinfo("Refresh", "Dashboard refreshed successfully!")
        except Exception as e:
            messagebox.showerror("Refresh Error", f"Failed to refresh: {str(e)}")
        
    def logout(self):
        """Logout and end session"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.end_session()
            self.tracking_active = False
            self.master.destroy()

    def set_rating(self, rating):
        self.rating_var.set(rating)
        self.update_stars(rating)
        messagebox.showinfo("Thank you!", f"You rated us {rating} star{'s' if rating > 1 else ''}!")

    def update_stars(self, rating):
        for idx, star in enumerate(self.stars, start=1):
            if idx <= rating:
                star.config(text="★")
            else:
                star.config(text="☆")

def launch_dashboard(username):
    root = tk.Tk()
    dashboard = ModernDashboard(root, username)
    root.mainloop()

if __name__ == "__main__":
    launch_dashboard("TestUser") 