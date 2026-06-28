import tkinter as tk
from tkinter import ttk, messagebox
from security_manager import security_manager
import threading
import time

class SecurityMonitor:
    def __init__(self, parent=None):
        if parent:
            self.window = tk.Toplevel(parent)
        else:
            self.window = tk.Tk()
            
        self.window.title("Security Monitor")
        self.window.geometry("700x500")
        self.window.configure(bg='#1a1a1a')
        
        self.setup_ui()
        self.start_monitoring()
        
    def setup_ui(self):
        # Main container
        main_frame = tk.Frame(self.window, bg='#1a1a1a')
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Title
        title_label = tk.Label(main_frame, text="🔒 Security Monitor", 
                             font=('Segoe UI', 18, 'bold'), 
                             bg='#1a1a1a', fg='#00ff88')
        title_label.pack(pady=(0, 20))
        
        # Security status cards
        status_frame = tk.Frame(main_frame, bg='#2a2a2a')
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
        events_frame = tk.Frame(main_frame, bg='#2a2a2a')
        events_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        tk.Label(events_frame, text="📋 Recent Security Events", 
               font=('Segoe UI', 14, 'bold'), 
               bg='#2a2a2a', fg='#ffffff').pack(pady=10)
        
        # Events listbox
        self.events_listbox = tk.Listbox(events_frame, bg='#3a3a3a', fg='#ffffff', 
                                       font=('Consolas', 10), height=15)
        self.events_listbox.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Controls frame
        controls_frame = tk.Frame(main_frame, bg='#2a2a2a')
        controls_frame.pack(fill='x', padx=10, pady=10)
        
        # Refresh button
        refresh_btn = tk.Button(controls_frame, text="🔄 Refresh", 
                              font=('Segoe UI', 12),
                              bg='#3498db', fg='white', 
                              command=self.refresh_data,
                              relief='flat', padx=20, pady=5)
        refresh_btn.pack(side='left', padx=5)
        
        # Clear logs button
        clear_btn = tk.Button(controls_frame, text="🗑️ Clear Logs", 
                            font=('Segoe UI', 12),
                            bg='#e74c3c', fg='white', 
                            command=self.clear_logs,
                            relief='flat', padx=20, pady=5)
        clear_btn.pack(side='left', padx=5)
        
        # Populate initial data
        self.populate_recent_events()
        
    def populate_recent_events(self):
        """Populate recent events"""
        self.events_listbox.delete(0, tk.END)
        
        recent_events = security_manager.get_recent_security_events(20)
        for event in recent_events:
            self.events_listbox.insert(tk.END, event.strip())
            
    def refresh_data(self):
        """Refresh all data"""
        self.populate_recent_events()
        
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
                self.refresh_data()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to clear logs: {str(e)}")
            
    def start_monitoring(self):
        """Start real-time monitoring"""
        def monitor():
            while True:
                try:
                    self.window.after(0, self.refresh_data)
                    time.sleep(10)  # Update every 10 seconds
                except:
                    break
                    
        # Start monitoring in background thread
        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()

def show_security_monitor(parent=None):
    """Convenience function to show security monitor"""
    try:
        return SecurityMonitor(parent)
    except Exception as e:
        messagebox.showerror("Security Monitor Error", f"Failed to open security monitor: {str(e)}")
        return None

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    
    security_monitor = show_security_monitor()
    if security_monitor:
        security_monitor.window.mainloop() 