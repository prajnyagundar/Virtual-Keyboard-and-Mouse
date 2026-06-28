import tkinter as tk
from tkinter import ttk, messagebox
from register_page import RegisterPage
from database_manager import authenticate_user, init_db
from virtual_keyboard import run_virtual_keyboard_app
from virtual_mouse import run_virtual_mouse_app
from dashboard import launch_dashboard
from PIL import Image, ImageTk
import os

class LoginPage:
    def __init__(self, master, on_login_success=None):
        self.master = master
        self.on_login_success = on_login_success
        self.master.title("Login - Virtual Interaction Suite")
        self.master.attributes('-fullscreen', True)

        # Load and set background image
        image_path = os.path.join(os.getcwd(), "loginimg.jpg")
        if os.path.exists(image_path):
            self.bg_image = Image.open(image_path)
            self.bg_image = self.bg_image.resize(
                (self.master.winfo_screenwidth(), self.master.winfo_screenheight()),
                Image.Resampling.LANCZOS
            )
            self.bg_photo = ImageTk.PhotoImage(self.bg_image)
            self.bg_label = tk.Label(self.master, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        else:
            # Fallback background
            self.master.configure(bg='#2c3e50')

        # Create main frame
        main_frame = tk.Frame(self.master, bg='#ffffff', relief='raised', bd=2)
        main_frame.place(relx=0.5, rely=0.5, anchor='center', width=400, height=450)

        # Title
        title_label = tk.Label(main_frame, text="Welcome Back", 
                              font=("Segoe UI", 24, "bold"), 
                              bg='#ffffff', fg='#2c3e50')
        title_label.pack(pady=(30, 20))

        # Username frame
        username_frame = tk.Frame(main_frame, bg='#ffffff')
        username_frame.pack(fill='x', padx=30, pady=10)

        username_label = tk.Label(username_frame, text="Username:", 
                                font=("Segoe UI", 12), 
                                bg='#ffffff', fg='#2c3e50')
        username_label.pack(anchor='w')

        self.username_entry = tk.Entry(username_frame, font=("Segoe UI", 12), 
                                     relief='solid', bd=1)
        self.username_entry.pack(fill='x', pady=(5, 0))

        # Password frame
        password_frame = tk.Frame(main_frame, bg='#ffffff')
        password_frame.pack(fill='x', padx=30, pady=10)

        password_label = tk.Label(password_frame, text="Password:", 
                                font=("Segoe UI", 12), 
                                bg='#ffffff', fg='#2c3e50')
        password_label.pack(anchor='w')

        self.password_entry = tk.Entry(password_frame, font=("Segoe UI", 12), 
                                     relief='solid', bd=1, show="*")
        self.password_entry.pack(fill='x', pady=(5, 0))

        # Security status
        self.security_label = tk.Label(main_frame, text="", 
                                     font=("Segoe UI", 10), 
                                     bg='#ffffff', fg='#e74c3c')
        self.security_label.pack(pady=(5, 0))

        # Login button
        self.login_btn = tk.Button(main_frame, text="Login", 
                                 font=("Segoe UI", 14, "bold"),
                                 bg='#3498db', fg='white', 
                                 command=self.login,
                                 relief='flat', padx=30, pady=10)
        self.login_btn.pack(pady=(10, 5))

        # Register button (ensure always visible, right after Login)
        self.register_btn = tk.Button(main_frame, text="New User? Register", 
                                   font=("Segoe UI", 12),
                                   bg='#27ae60', fg='white', 
                                   command=self.open_register_page,
                                   relief='flat', padx=20, pady=8)
        self.register_btn.pack(pady=(0, 10))

        # Security info
        security_info = tk.Label(main_frame, 
                               text="🔒 Your account will be locked after 5 failed attempts\n⏰ Lockout duration: 5 minutes",
                               font=("Segoe UI", 9), 
                               bg='#ffffff', fg='#7f8c8d',
                               justify='left')
        security_info.pack(pady=(0, 20))

        # Back button
        back_btn = tk.Button(main_frame, text="Back to Home", 
                           font=("Segoe UI", 12),
                           bg='#95a5a6', fg='white', 
                           command=self.go_back,
                           relief='flat', padx=20, pady=8)
        back_btn.pack(pady=10)

        # Bind Enter key to login
        self.master.bind('<Return>', lambda e: self.login())

        # Initialize database
        init_db()

    def login(self):
        """Handle user login with enhanced security"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        # Basic validation
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password!")
            return

        # Attempt authentication with security checks
        success, message = authenticate_user(username, password)
        
        if success:
            # Login successful - launch dashboard
            messagebox.showinfo("Success", "Login successful! Welcome to Virtual Interaction Suite.")
            self.master.destroy()
            launch_dashboard(username)
        else:
            # Login failed - show security message
            self.security_label.config(text=message, fg='#e74c3c')
            messagebox.showerror("Login Failed", message)

    def go_back(self):
        """Go back to previous screen"""
        if self.on_login_success:
            self.on_login_success()

    def open_register_page(self):
        """Open the registration page"""
        try:
            register_window = tk.Toplevel(self.master)
            register_window.title("Register - Virtual Interaction Suite")
            
            # Make sure the window is on top
            register_window.lift()
            register_window.focus_force()
            
            # Disable the main window
            self.master.attributes('-disabled', True)

            def on_register_close():
                self.master.attributes('-disabled', False)
                register_window.destroy()

            # Create the register page
            RegisterPage(register_window, on_registration_success=on_register_close)
            register_window.protocol("WM_DELETE_WINDOW", on_register_close)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open registration page: {str(e)}")
            self.master.attributes('-disabled', False)

if __name__ == '__main__':
    root = tk.Tk()
    app = LoginPage(root)
    root.mainloop()
