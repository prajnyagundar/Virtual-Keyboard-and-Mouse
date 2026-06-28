import tkinter as tk
from tkinter import ttk, messagebox
from security_manager import security_manager
from database_manager import get_security_events
import threading
import time

class SecurityPanel:
    def __init__(self, parent=None):
        if parent:
            self.window = tk.Toplevel(parent)
        else:
            self.window = tk.Tk()
            
        self.window.title("Security Monitoring Panel")
        self.window.geometry("800x600")
        self.window.configure(bg='#1a1a1a')
        
        # Make window resizable
        self.window.resizable(True, True)
        
        self.setup_ui()
        self.start_monitoring()
        
    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.window, bg='#1a1a1a')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame, text="🔒 Security Monitoring Panel", 
                             font=('Segoe UI', 18, 'bold'), 
                             bg='#1a1a1a', fg='#00ff88')
        title_label.pack(pady=(0, 20))
        
        # Create notebook for tabs
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill='both', expand=True)
        
        # Create tabs
        self.create_overview_tab(notebook)
        self.create_events_tab(notebook)
        self.create_sessions_tab(notebook)
        self.create_settings_tab(notebook)
        
    def create_overview_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Overview")
        
        # Security status cards
        status_frame = tk.Frame(frame, bg='#2a2a2a')
        status_frame.pack(fill='x', padx=10, pady=10)
        
        # Get security report
        report = security_manager.get_security_report()
        
        # Active sessions
        sessions_frame = tk.Frame(status_frame, bg='#3a3a3a', relief='flat', bd=1)
        sessions_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        
        tk.Label(sessions_frame, text="🟢 Active Sessions", 
               font=('Segoe UI', 12, 'bold'), 
               bg='#3a3a3a', fg='#00ff88').pack(pady=5)
        
        self.sessions_count_label = tk.Label(sessions_frame, text=str(report['active_sessions']), 
                                           font=('Segoe UI', 20, 'bold'), 
                                           bg='#3a3a3a', fg='#00ff88')
        self.sessions_count_label.pack(pady=5)
        
        # Failed attempts
        attempts_frame = tk.Frame(status_frame, bg='#3a3a3a', relief='flat', bd=1)
        attempts_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        
        tk.Label(attempts_frame, text="🔴 Failed Attempts", 
               font=('Segoe UI', 12, 'bold'), 
               bg='#3a3a3a', fg='#ff4444').pack(pady=5)
        
        self.attempts_count_label = tk.Label(attempts_frame, text=str(report['failed_attempts']), 
                                           font=('Segoe UI', 20, 'bold'), 
                                           bg='#3a3a3a', fg='#ff4444')
        self.attempts_count_label.pack(pady=5)
        
        # Locked accounts
        locked_frame = tk.Frame(status_frame, bg='#3a3a3a', relief='flat', bd=1)
        locked_frame.pack(side='left', fill='both', expand=True, padx=5, pady=5)
        
        tk.Label(locked_frame, text="🔒 Locked Accounts", 
               font=('Segoe UI', 12, 'bold'), 
               bg='#3a3a3a', fg='#ff8800').pack(pady=5)
        
        self.locked_count_label = tk.Label(locked_frame, text=str(len(report['locked_accounts'])), 
                                         font=('Segoe UI', 20, 'bold'), 
                                         bg='#3a3a3a', fg='#ff8800')
        self.locked_count_label.pack(pady=5)
        
        # Recent events
        events_frame = tk.Frame(frame, bg='#2a2a2a')
        events_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(events_frame, text="📋 Recent Security Events", 
               font=('Segoe UI', 14, 'bold'), 
               bg='#2a2a2a', fg='#ffffff').pack(pady=10)
        
        # Events listbox
        self.events_listbox = tk.Listbox(events_frame, bg='#3a3a3a', fg='#ffffff', 
                                       font=('Consolas', 10), height=10)
        self.events_listbox.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Populate events
        self.populate_recent_events()
        
    def create_events_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Security Events")
        
        # Controls frame
        controls_frame = tk.Frame(frame, bg='#2a2a2a')
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        # Refresh button
        refresh_btn = tk.Button(controls_frame, text="🔄 Refresh", 
                              font=('Segoe UI', 12),
                              bg='#3498db', fg='white', 
                              command=self.refresh_events,
                              relief='flat', padx=20, pady=5)
        refresh_btn.pack(side='left', padx=5)
        
        # Clear logs button
        clear_btn = tk.Button(controls_frame, text="🗑️ Clear Logs", 
                            font=('Segoe UI', 12),
                            bg='#e74c3c', fg='white', 
                            command=self.clear_logs,
                            relief='flat', padx=20, pady=5)
        clear_btn.pack(side='left', padx=5)
        
        # Events treeview
        tree_frame = tk.Frame(frame, bg='#2a2a2a')
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview
        columns = ('Time', 'Event Type', 'Username', 'Details')
        self.events_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        for col in columns:
            self.events_tree.heading(col, text=col)
            self.events_tree.column(col, width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.events_tree.yview)
        self.events_tree.configure(yscrollcommand=scrollbar.set)
        
        self.events_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Populate events
        self.populate_events_tree()
        
    def create_sessions_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Active Sessions")
        
        # Sessions treeview
        tree_frame = tk.Frame(frame, bg='#2a2a2a')
        tree_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create treeview
        columns = ('Username', 'Created', 'Last Activity', 'IP Address', 'User Agent')
        self.sessions_tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        for col in columns:
            self.sessions_tree.heading(col, text=col)
            self.sessions_tree.column(col, width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=self.sessions_tree.yview)
        self.sessions_tree.configure(yscrollcommand=scrollbar.set)
        
        self.sessions_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Controls frame
        controls_frame = tk.Frame(frame, bg='#2a2a2a')
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        # Terminate session button
        terminate_btn = tk.Button(controls_frame, text="🚫 Terminate Session", 
                                font=('Segoe UI', 12),
                                bg='#e74c3c', fg='white', 
                                command=self.terminate_session,
                                relief='flat', padx=20, pady=5)
        terminate_btn.pack(side='left', padx=5)
        
        # Populate sessions
        self.populate_sessions_tree()
        
    def create_settings_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Security Settings")
        
        # Settings frame
        settings_frame = tk.Frame(frame, bg='#2a2a2a')
        settings_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Max login attempts
        attempts_frame = tk.Frame(settings_frame, bg='#3a3a3a', relief='flat', bd=1)
        attempts_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(attempts_frame, text="Maximum Login Attempts:", 
               font=('Segoe UI', 12), 
               bg='#3a3a3a', fg='#ffffff').pack(side='left', padx=10, pady=10)
        
        self.max_attempts_var = tk.StringVar(value=str(security_manager.max_login_attempts))
        attempts_entry = tk.Entry(attempts_frame, textvariable=self.max_attempts_var, 
                                font=('Segoe UI', 12), width=10)
        attempts_entry.pack(side='right', padx=10, pady=10)
        
        # Lockout duration
        lockout_frame = tk.Frame(settings_frame, bg='#3a3a3a', relief='flat', bd=1)
        lockout_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(lockout_frame, text="Lockout Duration (seconds):", 
               font=('Segoe UI', 12), 
               bg='#3a3a3a', fg='#ffffff').pack(side='left', padx=10, pady=10)
        
        self.lockout_duration_var = tk.StringVar(value=str(security_manager.lockout_duration))
        lockout_entry = tk.Entry(lockout_frame, textvariable=self.lockout_duration_var, 
                               font=('Segoe UI', 12), width=10)
        lockout_entry.pack(side='right', padx=10, pady=10)
        
        # Session timeout
        timeout_frame = tk.Frame(settings_frame, bg='#3a3a3a', relief='flat', bd=1)
        timeout_frame.pack(fill='x', padx=10, pady=5)
        
        tk.Label(timeout_frame, text="Session Timeout (seconds):", 
               font=('Segoe UI', 12), 
               bg='#3a3a3a', fg='#ffffff').pack(side='left', padx=10, pady=10)
        
        self.session_timeout_var = tk.StringVar(value=str(security_manager.session_timeout))
        timeout_entry = tk.Entry(timeout_frame, textvariable=self.session_timeout_var, 
                               font=('Segoe UI', 12), width=10)
        timeout_entry.pack(side='right', padx=10, pady=10)
        
        # Save button
        save_btn = tk.Button(settings_frame, text="💾 Save Settings", 
                           font=('Segoe UI', 14, 'bold'),
                           bg='#27ae60', fg='white', 
                           command=self.save_security_settings,
                           relief='flat', padx=30, pady=10)
        save_btn.pack(pady=20)
        
    def populate_recent_events(self):
        """Populate recent events in the overview tab"""
        self.events_listbox.delete(0, tk.END)
        
        recent_events = security_manager.get_recent_security_events(10)
        for event in recent_events:
            self.events_listbox.insert(tk.END, event.strip())
            
    def populate_events_tree(self):
        """Populate events in the events tab"""
        # Clear existing items
        for item in self.events_tree.get_children():
            self.events_tree.delete(item)
            
        # Get events from database
        events = get_security_events(limit=100)
        
        for event in events:
            if len(event) >= 4:
                username, event_type, details, timestamp = event[:4]
                self.events_tree.insert('', 'end', values=(timestamp, event_type, username, details))
                
    def populate_sessions_tree(self):
        """Populate active sessions"""
        # Clear existing items
        for item in self.sessions_tree.get_children():
            self.sessions_tree.delete(item)
            
        # Get active sessions
        for session_token, session_data in security_manager.active_sessions.items():
            username = session_data['username']
            created = session_data['created_at'].strftime('%Y-%m-%d %H:%M:%S')
            last_activity = session_data['last_activity'].strftime('%Y-%m-%d %H:%M:%S')
            ip_address = session_data['ip_address']
            user_agent = session_data['user_agent']
            
            self.sessions_tree.insert('', 'end', values=(username, created, last_activity, ip_address, user_agent))
            
    def refresh_events(self):
        """Refresh events display"""
        self.populate_recent_events()
        self.populate_events_tree()
        self.populate_sessions_tree()
        
        # Update overview counts
        report = security_manager.get_security_report()
        self.sessions_count_label.config(text=str(report['active_sessions']))
        self.attempts_count_label.config(text=str(report['failed_attempts']))
        self.locked_count_label.config(text=str(len(report['locked_accounts'])))
        
    def clear_logs(self):
        """Clear security logs"""
        if messagebox.askyesno("Clear Logs", "Are you sure you want to clear all security logs?"):
            try:
                # Clear the log file
                with open('security.log', 'w') as f:
                    f.write('')
                messagebox.showinfo("Success", "Security logs cleared successfully!")
                self.refresh_events()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear logs: {str(e)}")
                
    def terminate_session(self):
        """Terminate selected session"""
        selection = self.sessions_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a session to terminate.")
            return
            
        if messagebox.askyesno("Terminate Session", "Are you sure you want to terminate this session?"):
            # Get session token from selection
            item = self.sessions_tree.item(selection[0])
            username = item['values'][0]
            
            # Find and terminate session
            for session_token, session_data in security_manager.active_sessions.items():
                if session_data['username'] == username:
                    security_manager.destroy_session(session_token)
                    break
                    
            messagebox.showinfo("Success", f"Session for {username} terminated successfully!")
            self.refresh_events()
            
    def save_security_settings(self):
        """Save security settings"""
        try:
            # Update security manager settings
            security_manager.max_login_attempts = int(self.max_attempts_var.get())
            security_manager.lockout_duration = int(self.lockout_duration_var.get())
            security_manager.session_timeout = int(self.session_timeout_var.get())
            
            messagebox.showinfo("Success", "Security settings saved successfully!")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values for all settings.")
            
    def start_monitoring(self):
        """Start real-time monitoring"""
        def monitor():
            while True:
                try:
                    self.window.after(0, self.refresh_events)
                    time.sleep(5)  # Update every 5 seconds
                except:
                    break
                    
        # Start monitoring in background thread
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()

def show_security_panel(parent=None):
    """Convenience function to show security panel"""
    try:
        return SecurityPanel(parent)
    except Exception as e:
        messagebox.showerror("Security Panel Error", f"Failed to open security panel: {str(e)}")
        return None

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    
    security_panel = show_security_panel()
    if security_panel:
        security_panel.window.mainloop() 