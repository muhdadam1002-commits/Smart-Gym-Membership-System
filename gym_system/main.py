import customtkinter as ctk

# Import all views
from views.login import LoginScreen
from views.admin_dashboard import AdminDashboard
from views.member_dashboard import MemberDashboard

# App theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Smart Gym Membership System")
        self.geometry("500x620")
        self.resizable(False, False)

        # Start with login screen
        self._show_login()

    def _clear_screen(self):
        """Remove all widgets from the window."""
        for widget in self.winfo_children():
            widget.destroy()

    def _show_login(self):
        """Show the login screen."""
        self._clear_screen()
        self.geometry("500x620")
        self.resizable(False, False)

        # Pass _on_login as callback
        # Login screen will call this after successful login
        LoginScreen(self, on_login_success=self._on_login)

    def _on_login(self, user):
        """
        Called after successful login.
        user = dict from database
               { user_id, full_name, email, role, ... }
        """
        self._clear_screen()

        if user["role"] == "admin":
            # Open admin dashboard
            self.geometry("1100x680")
            self.resizable(True, True)
            AdminDashboard(self, user=user, on_logout=self._show_login)

        else:
            # Open member dashboard
            self.geometry("750x580")
            self.resizable(False, False)
            MemberDashboard(self, user=user, on_logout=self._show_login)


if __name__ == "__main__":
    app = App()
    app.mainloop()