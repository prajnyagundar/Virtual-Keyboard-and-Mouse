import tkinter as tk
from tkinter import ttk
from register_page import RegisterPage
from login_page import LoginPage
from database_manager import init_db
from PIL import Image, ImageTk
import os

class HomePage:
    def __init__(self, master):
        self.master = master
        self.master.title("Virtual Interaction Home")
        self.master.attributes('-fullscreen', True)

        # Load and set background image
        image_path = os.path.join(os.getcwd(), "background2.jpg")
        self.bg_image = Image.open(image_path)
        self.bg_image = self.bg_image.resize(
            (self.master.winfo_screenwidth(), self.master.winfo_screenheight()),
            Image.LANCZOS
        )
        self.bg_photo = ImageTk.PhotoImage(self.bg_image)

        self.bg_label = tk.Label(self.master, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # Set up button styles
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Attractive.TButton",
                        font=("Segoe UI", 16, "bold"),
                        padding=14,
                        relief="flat",
                        background="#4f8cff",
                        foreground="white",
                        borderwidth=0,
                        focusthickness=3,
                        focuscolor="#2c80b4")
        style.map("Attractive.TButton",
                  background=[("active", "#1e5ab6"), ("!active", "#4f8cff")],
                  foreground=[("active", "#fff")],
                  relief=[("pressed", "groove"), ("!pressed", "flat")])

        # Exit full-screen button
        exit_btn = tk.Button(master, text="X", command=self.exit_app,
                             font=("Arial", 12), bg='red', fg='white', relief='flat')
        exit_btn.place(x=10, y=10, width=40, height=30)

        # Title Label
        title = tk.Label(master, text="Welcome to the Virtual Interaction Suite",
                         font=("Gabriola", 32, "bold"),
                         bg="#ffffff", fg="#333")
        title.place(relx=0.5, rely=0.3, anchor='center')

        # Register Button (custom attractive style)
        reg_btn = tk.Button(master, text="Register", command=self.open_register,
                           font=("Segoe UI", 18, "bold"),
                           bg="#6a82fb", fg="white",
                           activebackground="#fc5c7d", activeforeground="white",
                           relief="flat", bd=0,
                           highlightthickness=0,
                           padx=30, pady=10)
        reg_btn.place(relx=0.4, rely=0.5, anchor='center', width=200, height=65)
        reg_btn.configure(cursor="hand2")
        # Add shadow effect
        reg_btn.lift()
        # Hover effect
        def on_enter_reg(e): reg_btn.config(bg="#fc5c7d")
        def on_leave_reg(e): reg_btn.config(bg="#6a82fb")
        reg_btn.bind("<Enter>", on_enter_reg)
        reg_btn.bind("<Leave>", on_leave_reg)

        # Login Button (custom attractive style)
        login_btn = tk.Button(master, text="Login", command=self.open_login,
                            font=("Segoe UI", 18, "bold"),
                            bg="#6a82fb", fg="white",
                            activebackground="#fc5c7d", activeforeground="white",
                            relief="flat", bd=0,
                            highlightthickness=0,
                            padx=30, pady=10)
        login_btn.place(relx=0.6, rely=0.5, anchor='center', width=200, height=65)
        login_btn.configure(cursor="hand2")
        # Add shadow effect
        login_btn.lift()
        # Hover effect
        def on_enter_login(e): login_btn.config(bg="#fc5c7d")
        def on_leave_login(e): login_btn.config(bg="#6a82fb")
        login_btn.bind("<Enter>", on_enter_login)
        login_btn.bind("<Leave>", on_leave_login)

    def exit_app(self):
        self.master.destroy()

    def open_register(self):
        register_win = tk.Toplevel(self.master)
        self.master.withdraw()

        def reenable():
            self.master.deiconify()
            register_win.destroy()

        RegisterPage(register_win, on_registration_success=reenable)
        register_win.protocol("WM_DELETE_WINDOW", reenable)

    def open_login(self):
        login_win = tk.Toplevel(self.master)
        self.master.withdraw()

        def reenable():
            self.master.deiconify()
            login_win.destroy()

        LoginPage(login_win, on_login_success=reenable)
        login_win.protocol("WM_DELETE_WINDOW", reenable)


# Entry point
if __name__ == "__main__":
    try:
        init_db()
        root = tk.Tk()
        app = HomePage(root)
        root.mainloop()
    except Exception as e:
        print("An error occurred:", e)
