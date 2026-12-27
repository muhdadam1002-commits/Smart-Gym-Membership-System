import customtkinter as ctk
from tkinter import messagebox

# Import the authentication function from model
from model import authenticate_user

# Colors
PRIMARY    = "#E63946"   # red
BG_DARK    = "#0D0D0D"   # dark background
BG_CARD    = "#1A1A2E"   # card background
TEXT_WHITE = "#F1FAEE"
TEXT_GRAY  = "#A8DADC"


class LoginScreen(ctk.CTkFrame):
    def __init__(self, parent, on_login_success):
        """
        parent           = the main window (CTk)
        on_login_success = function to call after login
                           passes the user dict back
        """
        super().__init__(parent, fg_color=BG_DARK)
        self.pack(fill="both", expand=True)

        # Save the callback function
        self.on_login_success = on_login_success

        self._build()

    def _build(self):
        # ── Header ────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=BG_CARD,
                              corner_radius=0, height=150)
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(header,
                     text="💪",
                     font=("Arial", 50)).pack(pady=(18, 0))

        ctk.CTkLabel(header,
                     text="SMART GYM",
                     font=("Arial Black", 22, "bold"),
                     text_color=PRIMARY).pack()

        ctk.CTkLabel(header,
                     text="Membership System",
                     font=("Arial", 12),
                     text_color=TEXT_GRAY).pack(pady=(0, 14))

        # ── Login Card ────────────────────────────────
        card = ctk.CTkFrame(self, fg_color=BG_CARD, corner_radius=18)
        card.pack(padx=60, pady=30, fill="both", expand=True)

        ctk.CTkLabel(card,
                     text="Sign In",
                     font=("Arial Bold", 18, "bold"),
                     text_color=TEXT_WHITE).pack(pady=(22, 4))

        # Role selector (Admin or Member)
        role_frame = ctk.CTkFrame(card, fg_color="transparent")
        role_frame.pack(pady=10)

        self.role_var = ctk.StringVar(value="admin")

        ctk.CTkRadioButton(role_frame,
                           text="Admin",
                           variable=self.role_var,
                           value="admin",
                           fg_color=PRIMARY).pack(side="left", padx=18)

        ctk.CTkRadioButton(role_frame,
                           text="Member",
                           variable=self.role_var,
                           value="member",
                           fg_color=PRIMARY).pack(side="left", padx=18)

        # Email field
        ctk.CTkLabel(card,
                     text="Email",
                     text_color=TEXT_GRAY,
                     font=("Arial", 11),
                     anchor="w").pack(fill="x", padx=30)

        self.email_entry = ctk.CTkEntry(card,
                                        placeholder_text="you@gym.com",
                                        height=40,
                                        corner_radius=8)
        self.email_entry.pack(fill="x", padx=30, pady=(2, 10))

        # Password field
        ctk.CTkLabel(card,
                     text="Password",
                     text_color=TEXT_GRAY,
                     font=("Arial", 11),
                     anchor="w").pack(fill="x", padx=30)

        self.pw_entry = ctk.CTkEntry(card,
                                     placeholder_text="••••••••",
                                     show="•",
                                     height=40,
                                     corner_radius=8)
        self.pw_entry.pack(fill="x", padx=30, pady=(2, 20))

        # Login button
        ctk.CTkButton(card,
                      text="LOGIN",
                      height=44,
                      fg_color=PRIMARY,
                      hover_color="#C1121F",
                      font=("Arial Bold", 14, "bold"),
                      corner_radius=10,
                      command=self._handle_login).pack(fill="x", padx=30)

        # Default credentials hint
        ctk.CTkLabel(card,
                     text="Default admin → admin@gym.com / admin123",
                     font=("Arial", 10),
                     text_color=TEXT_GRAY).pack(pady=(14, 6))

    def _handle_login(self):
        """Check credentials then redirect to correct dashboard."""
        email    = self.email_entry.get().strip()
        password = self.pw_entry.get().strip()
        role     = self.role_var.get()

        # Validate empty fields
        if not email or not password:
            messagebox.showwarning("Missing Fields",
                                   "Please enter your email and password.")
            return

        # Check credentials from database
        user = authenticate_user(email, password)

        if not user:
            messagebox.showerror("Login Failed",
                                 "Invalid email or password.")
            return

        # Check if role matches
        if user["role"] != role:
            messagebox.showerror("Access Denied",
                                 f"This account is not registered as {role}.")
            return

        # Login success — pass user data to main.py
        self.on_login_success(user)