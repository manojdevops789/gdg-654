import customtkinter as ctk
from stock_aura.gui.styles import Colors, Fonts
from stock_aura.agent.api_client import api

class AuthWindow(ctk.CTk):
    def __init__(self, on_success_callback):
        super().__init__()
        
        self.on_success = on_success_callback
        
        self.title("Stock Aura - Login")
        self.geometry("400x500")
        self.configure(fg_color=Colors.BACKGROUND)
        
        # Center Window
        self.eval('tk::PlaceWindow . center')
        
        # Header
        self.header = ctk.CTkLabel(self, text="Stock Aura", font=Fonts.HEADER, text_color=Colors.TEXT_PRIMARY)
        self.header.pack(pady=(40, 20))
        
        # Tabs
        self.tabview = ctk.CTkTabview(self, width=350, height=300)
        self.tabview.pack(padx=20, pady=20)
        
        self.tabview.add("Login")
        self.tabview.add("Sign Up")
        
        # --- LOGIN TAB ---
        self.login_frame = self.tabview.tab("Login")
        
        self.user_entry = ctk.CTkEntry(self.login_frame, placeholder_text="Username")
        self.user_entry.pack(pady=10, padx=20, fill="x")
        
        self.pass_entry = ctk.CTkEntry(self.login_frame, placeholder_text="Password", show="*")
        self.pass_entry.pack(pady=10, padx=20, fill="x")
        
        self.login_btn = ctk.CTkButton(self.login_frame, text="Login", command=self.login_action)
        self.login_btn.pack(pady=20)
        
        # Forgot Password
        self.forgot_btn = ctk.CTkButton(self.login_frame, text="Forgot Password?", fg_color="transparent", text_color=Colors.ACCENT, hover_color=Colors.BACKGROUND, width=100, command=self.open_reset_dialog)
        self.forgot_btn.pack()
        
        self.login_status = ctk.CTkLabel(self.login_frame, text="", text_color="red")
        self.login_status.pack()
        
        # --- SIGNUP TAB ---
        self.signup_frame = self.tabview.tab("Sign Up")
        
        self.su_user_entry = ctk.CTkEntry(self.signup_frame, placeholder_text="Choose Username")
        self.su_user_entry.pack(pady=5, padx=20, fill="x")
        
        self.su_email_entry = ctk.CTkEntry(self.signup_frame, placeholder_text="Email Address (Optional)")
        self.su_email_entry.pack(pady=5, padx=20, fill="x")
        
        self.su_pass_entry = ctk.CTkEntry(self.signup_frame, placeholder_text="Choose Password", show="*")
        self.su_pass_entry.pack(pady=5, padx=20, fill="x")
        
        self.su_btn = ctk.CTkButton(self.signup_frame, text="Create Account", command=self.signup_action)
        self.su_btn.pack(pady=20)
        
        self.signup_status = ctk.CTkLabel(self.signup_frame, text="", text_color="green")
        self.signup_status.pack()
        
    def login_action(self):
        u = self.user_entry.get()
        p = self.pass_entry.get()
        
        success, msg = api.login(u, p)
        if success:
            self.login_status.configure(text="Success!", text_color="green")
            self.after(500, self.destroy_and_launch)
        else:
            self.login_status.configure(text=msg, text_color="red")
            
    def signup_action(self):
        u = self.su_user_entry.get()
        p = self.su_pass_entry.get()
        e = self.su_email_entry.get()
        
        success, msg = api.register(u, p, email=e)
        if success:
            self.signup_status.configure(text="Account Created! Switch to Login.", text_color="green")
            self.su_user_entry.delete(0, 'end')
            self.su_pass_entry.delete(0, 'end')
        else:
            self.signup_status.configure(text=msg, text_color="red")

    def open_reset_dialog(self):
        ResetPasswordDialog(self)

    def destroy_and_launch(self):
        self.destroy()
        self.on_success()

class ResetPasswordDialog(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Reset Password")
        self.geometry("350x400")
        
        # Step 1: Email
        self.step1_frame = ctk.CTkFrame(self)
        self.step1_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(self.step1_frame, text="Enter Email to receive OTP").pack(pady=10)
        self.email_entry = ctk.CTkEntry(self.step1_frame, placeholder_text="email@example.com")
        self.email_entry.pack(pady=5)
        
        ctk.CTkButton(self.step1_frame, text="Send OTP", command=self.send_otp).pack(pady=10)
        self.msg_label = ctk.CTkLabel(self.step1_frame, text="")
        self.msg_label.pack()

        # Step 2: OTP & New Pass (Hidden initially)
        self.step2_frame = ctk.CTkFrame(self)
        
        ctk.CTkLabel(self.step2_frame, text="Enter OTP Code").pack(pady=5)
        self.otp_entry = ctk.CTkEntry(self.step2_frame, placeholder_text="123456")
        self.otp_entry.pack(pady=5)
        
        ctk.CTkLabel(self.step2_frame, text="New Password").pack(pady=5)
        self.new_pass_entry = ctk.CTkEntry(self.step2_frame, show="*")
        self.new_pass_entry.pack(pady=5)
        
        ctk.CTkButton(self.step2_frame, text="Reset Password", command=self.do_reset).pack(pady=20)
        
    def send_otp(self):
        email = self.email_entry.get()
        success, msg = api.forgot_password(email)
        self.msg_label.configure(text=msg, text_color="green" if success else "red")
        if success:
            self.step1_frame.pack_forget()
            self.step2_frame.pack(fill="both", expand=True, padx=10, pady=10)

    def do_reset(self):
        email = self.email_entry.get()
        otp = self.otp_entry.get()
        new_pass = self.new_pass_entry.get()
        
        success, msg = api.reset_password(email, otp, new_pass)
        if success:
            self.step2_frame.pack_forget()
            ctk.CTkLabel(self, text="Password Changed Successfully!\nClose this window.", text_color="green").pack(pady=50)
        else:
            self.msg_label.configure(text=msg, text_color="red") # This label is in step1 frame, hidden. Oops.
            # Create a label in step2
            lbl = ctk.CTkLabel(self.step2_frame, text=msg, text_color="red")
            lbl.pack()
