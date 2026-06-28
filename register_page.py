import tkinter as tk
from tkinter import ttk, messagebox
from database_manager import init_db, register_user
from PIL import Image, ImageTk
import os

class RegisterPage:
    def __init__(self, master, on_registration_success=None):
        self.master = master
        self.on_registration_success = on_registration_success
        self.master.title("Register - Virtual Interaction Suite")
        # Set fullscreen
        self.master.attributes('-fullscreen', True)
        self.master.configure(bg='#eaf6fb')
        
        # Load and set fullscreen background image
        image_path = os.path.join(os.getcwd(), "regimg.jpg")
        if os.path.exists(image_path):
            try:
                self.bg_image = Image.open(image_path)
                self.bg_image = self.bg_image.resize((self.master.winfo_screenwidth(), self.master.winfo_screenheight()), Image.Resampling.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(self.bg_image)
                self.bg_label = tk.Label(self.master, image=self.bg_photo, borderwidth=0)
                self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            except Exception as e:
                print(f"Error loading background image: {e}")
                self.master.configure(bg='#eaf6fb')
        else:
            self.master.configure(bg='#eaf6fb')

        # Modern main frame with rounded corners (simulated)
        main_frame = tk.Frame(self.master, bg='#ffffff', relief='flat', bd=2, highlightthickness=0)
        main_frame.place(relx=0.5, rely=0.5, anchor='center', width=500, height=650)
        main_frame.configure(highlightbackground='#b2bec3', highlightcolor='#b2bec3')

        # Add a logo or icon (optional, if you have one)
        # logo_path = os.path.join(os.getcwd(), "logo.png")
        # if os.path.exists(logo_path):
        #     logo_img = Image.open(logo_path).resize((60, 60), Image.Resampling.LANCZOS)
        #     logo_photo = ImageTk.PhotoImage(logo_img)
        #     logo_label = tk.Label(main_frame, image=logo_photo, bg='#ffffff')
        #     logo_label.image = logo_photo
        #     logo_label.pack(pady=(18, 0))

        # Title
        title_label = tk.Label(main_frame, text="Create Account", 
                              font=("Segoe UI", 24, "bold"), 
                              bg='#ffffff', fg='#2c3e50')
        title_label.pack(pady=(28, 10))

        # ttk Style for rounded buttons
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Rounded.TButton",
                        font=("Segoe UI", 13, "bold"),
                        padding=8,
                        relief="flat",
                        background="#3498db",
                        foreground="white",
                        borderwidth=0,
                        focusthickness=3,
                        focuscolor="#2980b9")
        style.map("Rounded.TButton",
                  background=[("active", "#2980b9")])

        # Username frame
        username_frame = tk.Frame(main_frame, bg='#ffffff')
        username_frame.pack(fill='x', padx=30, pady=5)
        username_label = tk.Label(username_frame, text="Username:", 
                                font=("Segoe UI", 12), 
                                bg='#ffffff', fg='#2c3e50')
        username_label.pack(anchor='w')
        self.username_entry = tk.Entry(username_frame, font=("Segoe UI", 12), 
                                     relief='solid', bd=1)
        self.username_entry.pack(fill='x', pady=(5, 0))

        # Password frame
        password_frame = tk.Frame(main_frame, bg='#ffffff')
        password_frame.pack(fill='x', padx=30, pady=5)
        password_label = tk.Label(password_frame, text="Password:", 
                                font=("Segoe UI", 12), 
                                bg='#ffffff', fg='#2c3e50')
        password_label.pack(anchor='w')
        self.password_entry = tk.Entry(password_frame, font=("Segoe UI", 12), 
                                     relief='solid', bd=1, show="*")
        self.password_entry.pack(fill='x', pady=(5, 0))

        # Confirm password frame
        confirm_frame = tk.Frame(main_frame, bg='#ffffff')
        confirm_frame.pack(fill='x', padx=30, pady=5)
        confirm_label = tk.Label(confirm_frame, text="Confirm Password:", 
                               font=("Segoe UI", 12), 
                               bg='#ffffff', fg='#2c3e50')
        confirm_label.pack(anchor='w')
        self.confirm_entry = tk.Entry(confirm_frame, font=("Segoe UI", 12), 
                                    relief='solid', bd=1, show="*")
        self.confirm_entry.pack(fill='x', pady=(5, 0))

        # Password strength indicator
        self.strength_label = tk.Label(main_frame, text="", 
                                     font=("Segoe UI", 10), 
                                     bg='#ffffff', fg='#e74c3c')
        self.strength_label.pack(pady=(2, 0))

        # Register button
        self.register_btn = ttk.Button(main_frame, text="Register", 
                                    command=self.register, style="Rounded.TButton")
        self.register_btn.pack(pady=(5, 2), ipadx=10, ipady=2)

        # Back to login button
        back_btn = ttk.Button(main_frame, text="Back to Login", 
                           command=self.go_back, style="Rounded.TButton")
        back_btn.pack(pady=(0, 5), ipadx=6, ipady=1)

        # Bind password validation
        self.password_entry.bind('<KeyRelease>', self.check_password_strength)
        self.confirm_entry.bind('<KeyRelease>', self.check_password_match)

        # Initialize database
        init_db()

    def check_password_strength(self, event=None):
        """Check password strength in real-time"""
        password = self.password_entry.get()
        
        if len(password) == 0:
            self.strength_label.config(text="", fg='#7f8c8d')
            return
        
        # Check requirements
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(c in '!@#$%^&*(),.?":{}|<>' for c in password)
        is_long_enough = len(password) >= 8
        
        # Calculate strength
        strength = sum([has_upper, has_lower, has_digit, has_special, is_long_enough])
        
        if strength <= 2:
            self.strength_label.config(text="Weak Password", fg='#e74c3c')
        elif strength <= 4:
            self.strength_label.config(text="Medium Password", fg='#f39c12')
        else:
            self.strength_label.config(text="Strong Password", fg='#27ae60')

    def check_password_match(self, event=None):
        """Check if passwords match"""
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()
        
        if confirm and password != confirm:
            self.strength_label.config(text="Passwords don't match", fg='#e74c3c')
        elif confirm and password == confirm:
            self.strength_label.config(text="Passwords match", fg='#27ae60')

    def register(self):
        """Handle user registration with enhanced security"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        # Basic validation
        if not username or not password or not confirm:
            messagebox.showerror("Error", "All fields are required!")
            return

        if password != confirm:
            messagebox.showerror("Error", "Passwords don't match!")
            return

        # Attempt registration with security validation
        success, message = register_user(username, password)
        
        if success:
            messagebox.showinfo("Success", "Registration successful! You can now login.")
            if self.on_registration_success:
                self.on_registration_success()
        else:
            messagebox.showerror("Registration Failed", message)

    def clear_form(self):
        """Clear all form fields"""
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        self.confirm_entry.delete(0, tk.END)
        self.strength_label.config(text="", fg='#7f8c8d')
        # Set focus back to username field
        self.username_entry.focus()

    def go_back(self):
        """Go back to previous screen"""
        if self.on_registration_success:
            self.on_registration_success()


# Run independently
if __name__ == '__main__':
    from database_manager import init_db
    init_db()

    root = tk.Tk()
    root.withdraw()
    register_window = tk.Toplevel(root)
    app = RegisterPage(register_window, on_registration_success=lambda: print("Registration callback triggered!"))
    root.mainloop()
