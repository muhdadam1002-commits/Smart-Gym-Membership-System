import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import date, timedelta, datetime
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from model import (
    get_dashboard_stats,
    get_all_members,
    get_all_plans,
    register_member,
    get_member_by_id,
    update_member,
    delete_member,
    get_all_payments,
    add_membership_plan,
    update_membership_plan,
    delete_membership_plan,
    renew_membership,
    get_renewal_history,
    mark_attendance,
    get_all_attendance,
    search_active_members,
    get_today_attendance_count,
)

# Colors
PRIMARY    = "#E63946"
SECONDARY  = "#1D3557"
ACCENT     = "#457B9D"
BG_DARK    = "#0D0D0D"
BG_CARD    = "#1A1A2E"
BG_CARD2   = "#16213E"
TEXT_WHITE = "#F1FAEE"
TEXT_GRAY  = "#A8DADC"
SUCCESS    = "#2DC653"
WARNING    = "#FF9F1C"


def clear_frame(frame):
    """Remove all widgets inside a frame."""
    for widget in frame.winfo_children():
        widget.destroy()


def section_title(parent, text):
    """Show a section title with a red underline."""
    ctk.CTkLabel(
        parent,
        text=text,
        font=("Arial Bold", 16, "bold"),
        text_color=TEXT_WHITE
    ).pack(anchor="w", padx=20, pady=(18, 4))

    ctk.CTkFrame(
        parent,
        height=2,
        fg_color=PRIMARY
    ).pack(fill="x", padx=20, pady=(0, 10))


def stat_card(parent, title, value, color, col):
    """Create one stat card in the dashboard."""
    card = ctk.CTkFrame(parent, fg_color=BG_CARD2, corner_radius=14)
    card.grid(row=0, column=col, padx=10, pady=6, sticky="nsew")

    ctk.CTkLabel(
        card,
        text=title,
        font=("Arial", 11),
        text_color=TEXT_GRAY
    ).pack(pady=(14, 2))

    ctk.CTkLabel(
        card,
        text=str(value),
        font=("Arial Bold", 26, "bold"),
        text_color=color
    ).pack(pady=(0, 14))


class AdminDashboard(ctk.CTkFrame):
    def __init__(self, parent, user, on_logout):
        """
        parent    = main window
        user      = logged in admin data (dict)
        on_logout = function to call when logout clicked
        """
        super().__init__(parent, fg_color=BG_DARK)
        self.pack(fill="both", expand=True)

        self.user      = user
        self.on_logout = on_logout

        self._build_layout()
        self._show_dashboard()


    def _build_layout(self):
        """Create the sidebar and main content area."""

        # Sidebar (left)
        self.sidebar = ctk.CTkFrame(
            self, width=210,
            fg_color=BG_CARD,
            corner_radius=0
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Gym logo in sidebar
        ctk.CTkLabel(
            self.sidebar,
            text="💪 SMART GYM",
            font=("Arial Black", 15, "bold"),
            text_color=PRIMARY
        ).pack(pady=(24, 4))

        ctk.CTkLabel(
            self.sidebar,
            text="Admin Panel",
            font=("Arial", 11),
            text_color=TEXT_GRAY
        ).pack(pady=(0, 24))

        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color="#333"
        ).pack(fill="x", padx=16)

        # Navigation buttons
        nav_items = [
            ("🏠  Dashboard",         self._show_dashboard),
            ("➕  Register Member",   self._show_register),
            ("👥  Manage Members",    self._show_manage),
            ("📦  Membership Plans",  self._show_plans),
            ("💳  Payment Record",    self._show_payments),
            ("🔄  Renewals",          self._show_renewals),
            ("🗓  Attendance",        self._show_attendance),
            ("📊  Generate Report",   self._generate_report),
        ]

        for label, command in nav_items:
            ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="w",
                height=42,
                corner_radius=8,
                fg_color="transparent",
                hover_color=SECONDARY,
                font=("Arial", 13),
                text_color=TEXT_WHITE,
                command=command
            ).pack(fill="x", padx=12, pady=4)

        # Logout button at bottom
        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color="#333"
        ).pack(fill="x", padx=16, side="bottom", pady=8)

        ctk.CTkButton(
            self.sidebar,
            text="🚪  Logout",
            anchor="w",
            height=40,
            corner_radius=8,
            fg_color="transparent",
            hover_color="#3D0000",
            font=("Arial", 13),
            text_color=PRIMARY,
            command=self.on_logout
        ).pack(fill="x", padx=12, side="bottom", pady=4)

        # Main content area (right side, scrollable)
        self.content = ctk.CTkScrollableFrame(
            self,
            fg_color=BG_DARK,
            corner_radius=0
        )
        self.content.pack(side="left", fill="both", expand=True)


    def _show_dashboard(self):
        """Show the main dashboard with stats."""
        clear_frame(self.content)

        ctk.CTkLabel(
            self.content,
            text="Dashboard",
            font=("Arial Black", 22, "bold"),
            text_color=TEXT_WHITE
        ).pack(anchor="w", padx=24, pady=(20, 4))

        ctk.CTkLabel(
            self.content,
            text=f"Welcome back, {self.user['full_name']} 👋",
            font=("Arial", 13),
            text_color=TEXT_GRAY
        ).pack(anchor="w", padx=24)

        # Get stats from database
        try:
            stats = get_dashboard_stats()
            checked_in_today = get_today_attendance_count()
        except Exception as e:
            ctk.CTkLabel(
                self.content,
                text=f"⚠ Error loading dashboard data:\n\n{e}",
                text_color=PRIMARY,
                font=("Arial", 13),
                wraplength=700,
                justify="left"
            ).pack(anchor="w", padx=24, pady=30)
            return

        # Stat cards row
        stat_row = ctk.CTkFrame(self.content, fg_color="transparent")
        stat_row.pack(fill="x", padx=20, pady=16)

        for i in range(5):
            stat_row.columnconfigure(i, weight=1)

        stat_card(stat_row, "Total Members",
                  stats["total_members"],       TEXT_WHITE, 0)
        stat_card(stat_row, "Active Memberships",
                  stats["active_memberships"],  SUCCESS,    1)
        stat_card(stat_row, "Expiring (7 days)",
                  stats["expiring_soon"],        WARNING,    2)
        stat_card(stat_row, "Total Revenue (RM)",
                  f"{stats['total_revenue']:.2f}", PRIMARY,  3)
        stat_card(stat_row, "Checked In Today",
                  checked_in_today,              ACCENT,    4)

        # Quick action buttons
        section_title(self.content, "Quick Actions")

        btn_row = ctk.CTkFrame(self.content, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkButton(
            btn_row,
            text="➕ Register New Member",
            fg_color=PRIMARY,
            hover_color="#C1121F",
            height=42,
            corner_radius=10,
            command=self._show_register
        ).pack(side="left", padx=(0, 12))

        ctk.CTkButton(
            btn_row,
            text="👥 View All Members",
            fg_color=ACCENT,
            hover_color=SECONDARY,
            height=42,
            corner_radius=10,
            command=self._show_manage
        ).pack(side="left", padx=(0, 12))

        ctk.CTkButton(
            btn_row,
            text="🗓 Mark Attendance",
            fg_color=SUCCESS,
            hover_color="#1E8E3E",
            height=42,
            corner_radius=10,
            command=self._show_attendance
        ).pack(side="left")

        # Recent members table
        section_title(self.content, "Recent Members")
        try:
            self._build_mini_table(self.content)
        except Exception as e:
            ctk.CTkLabel(
                self.content,
                text=f"⚠ Error loading recent members:\n\n{e}",
                text_color=PRIMARY,
                font=("Arial", 13),
                wraplength=700,
                justify="left"
            ).pack(anchor="w", padx=24, pady=10)


    def _show_register(self):
        """Show the register new member form."""
        clear_frame(self.content)
        section_title(self.content, "Register New Member")

        # Get plans from database
        plans     = get_all_plans()
        plan_map  = {
            f"{p['plan_name']}  —  RM{p['price']:.0f}/month": p
            for p in plans
        }
        plan_labels = list(plan_map.keys())

        # Form card
        form = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=14)
        form.pack(padx=24, pady=8, fill="x")

        # Helper to create one form row
        def form_row(label, widget_type, **kwargs):
            row = ctk.CTkFrame(form, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=5)

            ctk.CTkLabel(
                row,
                text=label,
                width=150,
                anchor="w",
                text_color=TEXT_GRAY,
                font=("Arial", 12)
            ).pack(side="left")

            widget = widget_type(row, **kwargs)
            widget.pack(side="left", fill="x", expand=True)
            return widget

        if not plan_labels:
            ctk.CTkLabel(
                form,
                text="⚠ No membership plans found. Please add a plan first under "
                     "'Membership Plans'.",
                text_color=WARNING,
                wraplength=480,
                justify="left"
            ).pack(padx=20, pady=20)
            return

        # Form fields
        name_entry  = form_row("Full Name *",  ctk.CTkEntry,
                               placeholder_text="Ahmad bin Ali", height=36)
        email_entry = form_row("Email *",      ctk.CTkEntry,
                               placeholder_text="ahmad@email.com", height=36)
        phone_entry = form_row("Phone",        ctk.CTkEntry,
                               placeholder_text="01X-XXXXXXX", height=36)
        pw_entry    = form_row("Password *",   ctk.CTkEntry,
                               placeholder_text="min 6 characters",
                               show="•", height=36)

        # Gender selector
        gender_var = ctk.StringVar(value="Male")
        gender_row = ctk.CTkFrame(form, fg_color="transparent")
        gender_row.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            gender_row,
            text="Gender *",
            width=150,
            anchor="w",
            text_color=TEXT_GRAY,
            font=("Arial", 12)
        ).pack(side="left")

        for gender in ["Male", "Female"]:
            ctk.CTkRadioButton(
                gender_row,
                text=gender,
                variable=gender_var,
                value=gender,
                fg_color=PRIMARY
            ).pack(side="left", padx=12)

        # Membership plan dropdown
        plan_var = ctk.StringVar(value=plan_labels[0])
        plan_row = ctk.CTkFrame(form, fg_color="transparent")
        plan_row.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            plan_row,
            text="Membership Plan *",
            width=150,
            anchor="w",
            text_color=TEXT_GRAY,
            font=("Arial", 12)
        ).pack(side="left")

        ctk.CTkOptionMenu(
            plan_row,
            variable=plan_var,
            values=plan_labels,
            fg_color=BG_CARD2,
            button_color=ACCENT,
            width=320,
            height=36
        ).pack(side="left")

        # Payment method
        pay_var = ctk.StringVar(value="Cash")
        pay_row = ctk.CTkFrame(form, fg_color="transparent")
        pay_row.pack(fill="x", padx=20, pady=5)

        ctk.CTkLabel(
            pay_row,
            text="Payment Method *",
            width=150,
            anchor="w",
            text_color=TEXT_GRAY,
            font=("Arial", 12)
        ).pack(side="left")

        for method in ["Cash", "Online Transfer", "Card"]:
            ctk.CTkRadioButton(
                pay_row,
                text=method,
                variable=pay_var,
                value=method,
                fg_color=PRIMARY
            ).pack(side="left", padx=12)

        # Start date
        start_entry = form_row("Start Date *", ctk.CTkEntry,
                               placeholder_text="YYYY-MM-DD", height=36)
        start_entry.insert(0, str(date.today()))

        # Status message label
        status_label = ctk.CTkLabel(form, text="", font=("Arial", 12))
        status_label.pack(pady=4)

        # Register button
        def do_register():
            # Get all values from form
            plan     = plan_map[plan_var.get()]
            name     = name_entry.get().strip()
            email    = email_entry.get().strip()
            phone    = phone_entry.get().strip()
            password = pw_entry.get().strip()
            gender   = gender_var.get()
            pay      = pay_var.get()
            start    = start_entry.get().strip()

            # Validate required fields
            if not all([name, email, password, start]):
                messagebox.showwarning(
                    "Missing Fields",
                    "Please fill in all required (*) fields."
                )
                return

            # Validate password length
            if len(password) < 6:
                messagebox.showwarning(
                    "Weak Password",
                    "Password must be at least 6 characters."
                )
                return

            # Validate date format
            try:
                start_date = date.fromisoformat(start)
            except ValueError:
                messagebox.showerror(
                    "Invalid Date",
                    "Please use YYYY-MM-DD format."
                )
                return

            # Calculate end date based on plan duration
            end_date = start_date + timedelta(days=30 * plan["duration"])
            amount   = float(plan["price"])

            # Call model to save to database
            success, message = register_member(
                name, email, phone, gender,
                password, plan["plan_id"],
                start_date, end_date,
                amount, pay
            )

            if success:
                status_label.configure(
                    text=f"✅ {message}",
                    text_color=SUCCESS
                )
                # Clear form after success
                for entry in [name_entry, email_entry,
                              phone_entry, pw_entry]:
                    entry.delete(0, "end")
                start_entry.delete(0, "end")
                start_entry.insert(0, str(date.today()))
            else:
                status_label.configure(
                    text=f"❌ {message}",
                    text_color=PRIMARY
                )

        ctk.CTkButton(
            form,
            text="REGISTER MEMBER",
            height=44,
            fg_color=PRIMARY,
            hover_color="#C1121F",
            font=("Arial Bold", 14, "bold"),
            corner_radius=10,
            command=do_register
        ).pack(padx=20, pady=(8, 20), fill="x")


    def _show_manage(self):
        """Show manage members screen with search, edit, renew, delete."""
        clear_frame(self.content)
        section_title(self.content, "Manage Members")

        # Search bar
        search_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 10))

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._refresh_table())

        ctk.CTkEntry(
            search_frame,
            textvariable=self.search_var,
            placeholder_text="🔍  Search by name or email...",
            height=38,
            corner_radius=8,
            width=320
        ).pack(side="left")

        # Table container
        self.table_frame = ctk.CTkFrame(
            self.content,
            fg_color=BG_CARD,
            corner_radius=14
        )
        self.table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        self._refresh_table()

    def _refresh_table(self):
        """Reload the members table (also used after edit/renew/delete)."""
        clear_frame(self.table_frame)

        # Get members from database
        members = get_all_members()

        # Filter by search query if any
        query = self.search_var.get().lower() if hasattr(self, "search_var") else ""
        if query:
            members = [
                m for m in members
                if query in m["full_name"].lower()
                or query in m["email"].lower()
            ]

        # Table style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Gym.Treeview",
                        background=BG_CARD2,
                        foreground=TEXT_WHITE,
                        fieldbackground=BG_CARD2,
                        rowheight=34,
                        font=("Arial", 11))
        style.configure("Gym.Treeview.Heading",
                        background=SECONDARY,
                        foreground=TEXT_WHITE,
                        font=("Arial Bold", 11, "bold"))
        style.map("Gym.Treeview",
                  background=[("selected", ACCENT)])

        # Table columns
        columns = ("ID", "Name", "Email", "Phone", "Gender", "Plan", "End Date", "Status")
        widths  = (40, 150, 180, 110, 70, 90, 100, 80)

        tree = ttk.Treeview(
            self.table_frame,
            columns=columns,
            show="headings",
            style="Gym.Treeview",
            selectmode="browse"
        )

        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(
                col,
                width=width,
                anchor="center" if col in ("ID", "Gender", "Status") else "w"
            )

        # Insert rows
        for member in members:
            status = member["membership_status"] or "N/A"
            tag    = "active" if status == "active" else "expired"

            tree.insert(
                "", "end",
                iid=str(member["user_id"]),
                values=(
                    member["user_id"],
                    member["full_name"],
                    member["email"],
                    member["phone"]   or "-",
                    member["gender"]  or "-",
                    member["plan_name"] or "N/A",
                    str(member["end_date"]) if member["end_date"] else "N/A",
                    status.upper()
                ),
                tags=(tag,)
            )

        tree.tag_configure("active",  foreground="#A8FFBD")
        tree.tag_configure("expired", foreground=WARNING)
        tree.pack(fill="both", expand=True, padx=4, pady=4)

        # Edit / Renew / Delete buttons
        btn_row = ctk.CTkFrame(self.table_frame, fg_color="transparent")
        btn_row.pack(pady=10)

        def get_selected_id():
            """Get the selected member's ID from table."""
            selected = tree.selection()
            if not selected:
                messagebox.showwarning(
                    "No Selection",
                    "Please select a member first."
                )
                return None
            return int(selected[0])

        def edit_selected():
            uid = get_selected_id()
            if uid:
                self._open_edit_dialog(uid)

        def renew_selected():
            uid = get_selected_id()
            if uid:
                self._open_renew_dialog(uid)

        def delete_selected():
            uid = get_selected_id()
            if uid:
                member = get_member_by_id(uid)
                confirmed = messagebox.askyesno(
                    "Delete Member",
                    f"Are you sure you want to delete {member['full_name']}?\n"
                    "This action cannot be undone."
                )
                if confirmed:
                    success, message = delete_member(uid)
                    if success:
                        messagebox.showinfo("Deleted", message)
                        self._refresh_table()
                    else:
                        messagebox.showerror("Error", message)

        ctk.CTkButton(
            btn_row,
            text="✏️  Edit",
            width=110,
            height=38,
            fg_color=ACCENT,
            hover_color=SECONDARY,
            corner_radius=8,
            command=edit_selected
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            btn_row,
            text="🔄  Renew",
            width=110,
            height=38,
            fg_color=SUCCESS,
            hover_color="#1E8E3E",
            corner_radius=8,
            command=renew_selected
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            btn_row,
            text="🗑  Delete",
            width=110,
            height=38,
            fg_color="#7D0000",
            hover_color="#3D0000",
            corner_radius=8,
            command=delete_selected
        ).pack(side="left", padx=8)

    def _open_edit_dialog(self, user_id):
        """Open a popup window to edit member info."""
        member = get_member_by_id(user_id)
        if not member:
            return

        # Popup window
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Member")
        dialog.geometry("440x380")
        dialog.configure(fg_color=BG_CARD)
        dialog.grab_set()  # focus on this window

        ctk.CTkLabel(
            dialog,
            text="Edit Member Information",
            font=("Arial Bold", 16, "bold"),
            text_color=TEXT_WHITE
        ).pack(pady=(16, 10))

        # Helper to create form field
        def dialog_field(label, default_value):
            row = ctk.CTkFrame(dialog, fg_color="transparent")
            row.pack(fill="x", padx=24, pady=4)

            ctk.CTkLabel(
                row,
                text=label,
                width=100,
                anchor="w",
                text_color=TEXT_GRAY
            ).pack(side="left")

            entry = ctk.CTkEntry(row, height=34)
            entry.insert(0, default_value or "")
            entry.pack(side="left", fill="x", expand=True)
            return entry

        name_entry  = dialog_field("Full Name", member["full_name"])
        email_entry = dialog_field("Email",     member["email"])
        phone_entry = dialog_field("Phone",     member["phone"] or "")

        # Gender dropdown
        gender_row = ctk.CTkFrame(dialog, fg_color="transparent")
        gender_row.pack(fill="x", padx=24, pady=4)

        ctk.CTkLabel(
            gender_row,
            text="Gender",
            width=100,
            anchor="w",
            text_color=TEXT_GRAY
        ).pack(side="left")

        gender_var = ctk.StringVar(value=member.get("gender", "Male"))
        ctk.CTkOptionMenu(
            gender_row,
            variable=gender_var,
            values=["Male", "Female"],
            fg_color=BG_CARD2,
            button_color=ACCENT,
            width=160,
            height=34
        ).pack(side="left")

        # Status message
        status_label = ctk.CTkLabel(dialog, text="", font=("Arial", 11))
        status_label.pack()

        def save_changes():
            success, message = update_member(
                user_id,
                name_entry.get().strip(),
                email_entry.get().strip(),
                phone_entry.get().strip(),
                gender_var.get()
            )
            if success:
                status_label.configure(
                    text=f"✅ {message}",
                    text_color=SUCCESS
                )
                self._refresh_table()
            else:
                status_label.configure(
                    text=f"❌ {message}",
                    text_color=PRIMARY
                )

        ctk.CTkButton(
            dialog,
            text="SAVE CHANGES",
            height=40,
            fg_color=PRIMARY,
            hover_color="#C1121F",
            corner_radius=8,
            command=save_changes
        ).pack(padx=24, pady=12, fill="x")

    def _open_renew_dialog(self, user_id):
        """Popup to renew a member's membership."""
        member = get_member_by_id(user_id)
        if not member:
            return

        plans = get_all_plans()
        if not plans:
            messagebox.showwarning(
                "No Plans",
                "Please add a membership plan first under 'Membership Plans'."
            )
            return

        plan_map = {
            f"{p['plan_name']}  —  RM{p['price']:.0f}/month": p
            for p in plans
        }
        plan_labels = list(plan_map.keys())

        dialog = ctk.CTkToplevel(self)
        dialog.title("Renew Membership")
        dialog.geometry("420x330")
        dialog.configure(fg_color=BG_CARD)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text=f"Renew Membership\n{member['full_name']}",
            font=("Arial Bold", 15, "bold"),
            text_color=TEXT_WHITE,
            justify="center"
        ).pack(pady=(16, 12), padx=20)

        plan_var = ctk.StringVar(value=plan_labels[0])
        plan_row = ctk.CTkFrame(dialog, fg_color="transparent")
        plan_row.pack(fill="x", padx=24, pady=6)

        ctk.CTkLabel(
            plan_row, text="Plan", width=90, anchor="w", text_color=TEXT_GRAY
        ).pack(side="left")

        ctk.CTkOptionMenu(
            plan_row,
            variable=plan_var,
            values=plan_labels,
            fg_color=BG_CARD2,
            button_color=ACCENT,
            width=250
        ).pack(side="left")

        pay_var = ctk.StringVar(value="Cash")
        pay_row = ctk.CTkFrame(dialog, fg_color="transparent")
        pay_row.pack(fill="x", padx=24, pady=10)

        ctk.CTkLabel(
            pay_row, text="Payment", width=90, anchor="w", text_color=TEXT_GRAY
        ).pack(side="left")

        for method in ["Cash", "Online Transfer", "Card"]:
            ctk.CTkRadioButton(
                pay_row, text=method, variable=pay_var, value=method, fg_color=PRIMARY
            ).pack(side="left", padx=6)

        status_label = ctk.CTkLabel(dialog, text="", font=("Arial", 11))
        status_label.pack(pady=8)

        def do_renew():
            plan = plan_map[plan_var.get()]
            success, message = renew_membership(user_id, plan["plan_id"], pay_var.get())

            if success:
                status_label.configure(text=f"✅ {message}", text_color=SUCCESS)
                self._refresh_table()
                dialog.after(900, dialog.destroy)
            else:
                status_label.configure(text=f"❌ {message}", text_color=PRIMARY)

        ctk.CTkButton(
            dialog,
            text="CONFIRM RENEWAL",
            height=42,
            fg_color=SUCCESS,
            hover_color="#1E8E3E",
            corner_radius=8,
            command=do_renew
        ).pack(padx=24, pady=10, fill="x")


    def _show_plans(self):
        """Show membership plans screen — admin can add/edit/delete plans."""
        clear_frame(self.content)
        section_title(self.content, "Membership Plans")

        btn_row = ctk.CTkFrame(self.content, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=(0, 10))

        ctk.CTkButton(
            btn_row,
            text="➕  Add New Plan",
            fg_color=PRIMARY,
            hover_color="#C1121F",
            height=38,
            corner_radius=8,
            command=lambda: self._open_plan_dialog()
        ).pack(side="left")

        self.plans_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        self.plans_frame.pack(fill="both", expand=True, padx=20, pady=4)

        self._refresh_plans()

    def _refresh_plans(self):
        """Reload the plan cards (also used after add/edit/delete)."""
        clear_frame(self.plans_frame)

        plans = get_all_plans()

        for col in range(3):
            self.plans_frame.columnconfigure(col, weight=1)

        if not plans:
            ctk.CTkLabel(
                self.plans_frame,
                text="No membership plans yet. Click 'Add New Plan' to create one.",
                text_color=TEXT_GRAY
            ).grid(row=0, column=0, padx=10, pady=20, sticky="w")
            return

        for idx, plan in enumerate(plans):
            card = ctk.CTkFrame(self.plans_frame, fg_color=BG_CARD2, corner_radius=14)
            card.grid(row=idx // 3, column=idx % 3, padx=10, pady=10, sticky="nsew")

            ctk.CTkLabel(
                card,
                text=plan["plan_name"],
                font=("Arial Black", 16, "bold"),
                text_color=PRIMARY
            ).pack(pady=(16, 2), padx=16)

            ctk.CTkLabel(
                card,
                text=f"RM {plan['price']:.2f} / month",
                font=("Arial Bold", 14, "bold"),
                text_color=TEXT_WHITE
            ).pack(pady=2)

            ctk.CTkLabel(
                card,
                text=f"Duration: {plan['duration']} month(s)",
                font=("Arial", 11),
                text_color=TEXT_GRAY
            ).pack(pady=2)

            if plan.get("benefits"):
                ctk.CTkLabel(
                    card,
                    text=plan["benefits"],
                    font=("Arial", 10),
                    text_color=TEXT_GRAY,
                    wraplength=200,
                    justify="center"
                ).pack(pady=(4, 8), padx=12)

            action_row = ctk.CTkFrame(card, fg_color="transparent")
            action_row.pack(pady=(0, 14))

            ctk.CTkButton(
                action_row,
                text="Edit",
                width=80,
                height=32,
                fg_color=ACCENT,
                hover_color=SECONDARY,
                corner_radius=8,
                command=lambda p=plan: self._open_plan_dialog(p)
            ).pack(side="left", padx=4)

            ctk.CTkButton(
                action_row,
                text="Delete",
                width=80,
                height=32,
                fg_color="#7D0000",
                hover_color="#3D0000",
                corner_radius=8,
                command=lambda p=plan: self._delete_plan(p)
            ).pack(side="left", padx=4)

    def _delete_plan(self, plan):
        confirmed = messagebox.askyesno(
            "Delete Plan",
            f"Are you sure you want to delete '{plan['plan_name']}'?"
        )
        if not confirmed:
            return

        success, message = delete_membership_plan(plan["plan_id"])
        if success:
            messagebox.showinfo("Deleted", message)
            self._refresh_plans()
        else:
            messagebox.showerror("Error", message)

    def _open_plan_dialog(self, plan=None):
        """Popup to add a new plan, or edit/change an existing one."""
        is_edit = plan is not None

        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Plan" if is_edit else "Add New Plan")
        dialog.geometry("420x440")
        dialog.configure(fg_color=BG_CARD)
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="Edit Membership Plan" if is_edit else "Add Membership Plan",
            font=("Arial Bold", 16, "bold"),
            text_color=TEXT_WHITE
        ).pack(pady=(16, 10))

        def field(label, default=""):
            row = ctk.CTkFrame(dialog, fg_color="transparent")
            row.pack(fill="x", padx=24, pady=4)

            ctk.CTkLabel(
                row, text=label, width=130, anchor="w", text_color=TEXT_GRAY
            ).pack(side="left")

            entry = ctk.CTkEntry(row, height=34)
            entry.insert(0, str(default))
            entry.pack(side="left", fill="x", expand=True)
            return entry

        name_entry     = field("Plan Name",          plan["plan_name"] if is_edit else "")
        price_entry    = field("Price (RM/month)",   plan["price"]     if is_edit else "")
        duration_entry = field("Duration (months)",  plan["duration"]  if is_edit else "1")

        ctk.CTkLabel(
            dialog, text="Benefits (comma-separated)", anchor="w", text_color=TEXT_GRAY
        ).pack(fill="x", padx=24, pady=(8, 2))

        benefits_box = ctk.CTkTextbox(dialog, height=90)
        benefits_box.pack(fill="x", padx=24)
        if is_edit and plan.get("benefits"):
            benefits_box.insert("1.0", plan["benefits"])
        else:
            benefits_box.insert("1.0", "Gym access, Locker, Free WiFi")

        status_label = ctk.CTkLabel(dialog, text="", font=("Arial", 11))
        status_label.pack(pady=4)

        def save_plan():
            name          = name_entry.get().strip()
            price_text    = price_entry.get().strip()
            duration_text = duration_entry.get().strip()
            benefits      = benefits_box.get("1.0", "end").strip()

            if not all([name, price_text, duration_text]):
                messagebox.showwarning("Missing Fields", "Please fill in all fields.")
                return

            try:
                price    = float(price_text)
                duration = int(duration_text)
            except ValueError:
                messagebox.showerror("Invalid Input", "Price and duration must be numbers.")
                return

            if is_edit:
                success, message = update_membership_plan(
                    plan["plan_id"], name, price, duration, benefits
                )
            else:
                success, message = add_membership_plan(name, price, duration, benefits)

            if success:
                status_label.configure(text=f"✅ {message}", text_color=SUCCESS)
                self._refresh_plans()
                dialog.after(700, dialog.destroy)
            else:
                status_label.configure(text=f"❌ {message}", text_color=PRIMARY)

        ctk.CTkButton(
            dialog,
            text="SAVE PLAN",
            height=40,
            fg_color=PRIMARY,
            hover_color="#C1121F",
            corner_radius=8,
            command=save_plan
        ).pack(padx=24, pady=14, fill="x")


    def _show_renewals(self):
        """Show renewal history — admin can see who renewed."""
        clear_frame(self.content)
        section_title(self.content, "Renewal History")

        table_frame = ctk.CTkFrame(
            self.content,
            fg_color=BG_CARD,
            corner_radius=14
        )
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        history = get_renewal_history()

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Renewal.Treeview",
            background=BG_CARD2,
            foreground=TEXT_WHITE,
            fieldbackground=BG_CARD2,
            rowheight=34,
            font=("Arial", 11)
        )
        style.configure(
            "Renewal.Treeview.Heading",
            background=SECONDARY,
            foreground=TEXT_WHITE,
            font=("Arial Bold", 11, "bold")
        )

        columns = ("Member", "Email", "Plan", "Amount", "Renewed On", "Method", "New Expiry")
        widths  = (150, 180, 100, 90, 130, 130, 110)

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Renewal.Treeview"
        )

        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=width, anchor="center" if col == "Amount" else "w")

        for r in history:
            tree.insert(
                "", "end",
                values=(
                    r["full_name"],
                    r["email"],
                    r["plan_name"] or "-",
                    f"RM {r['amount']:.2f}",
                    r["payment_date"],
                    r["payment_method"],
                    r["new_end_date"] or "-"
                )
            )

        tree.pack(fill="both", expand=True, padx=5, pady=5)

        if not history:
            ctk.CTkLabel(
                table_frame,
                text="No renewals recorded yet.",
                text_color=TEXT_GRAY
            ).pack(pady=20)


    def _show_payments(self):

        clear_frame(self.content)

        section_title(self.content, "Payment Record")

        table_frame = ctk.CTkFrame(
            self.content,
            fg_color=BG_CARD,
        corner_radius=14
        )
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        payments = get_all_payments()

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Payment.Treeview",
            background=BG_CARD2,
            foreground=TEXT_WHITE,
            fieldbackground=BG_CARD2,
            rowheight=34,
            font=("Arial",11)
        )

        style.configure(
            "Payment.Treeview.Heading",
            background=SECONDARY,
            foreground=TEXT_WHITE,
            font=("Arial Bold",11,"bold")
        )

        columns = (
            "Payment ID",
            "Member",
            "Membership ID",
            "Amount",
            "Payment Date",
            "Method",
            "Status"
        )

        tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Payment.Treeview"
        )

        widths = (90,180,110,90,120,140,90)

        for col,width in zip(columns,widths):
            tree.heading(col,text=col)
            tree.column(col,width=width,anchor="center")

        for payment in payments:

            tree.insert(
                "",
                "end",
                values=(
                    payment["payment_id"],
                    payment["full_name"],
                    payment["membership_id"],
                    f"RM {payment['amount']:.2f}",
                    payment["payment_date"],
                    payment["payment_method"],
                    payment["status"]
                )
            )

        tree.pack(fill="both",expand=True,padx=5,pady=5)


    def _show_attendance(self):
        """Attendance screen — admin can check members in and see who attended."""
        clear_frame(self.content)
        section_title(self.content, "Attendance")

        # ── Check-in box ─────────────────────────────
        checkin_frame = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=14)
        checkin_frame.pack(fill="x", padx=20, pady=(0, 14))

        ctk.CTkLabel(
            checkin_frame,
            text="Mark Attendance",
            font=("Arial Bold", 14, "bold"),
            text_color=TEXT_WHITE
        ).pack(anchor="w", padx=20, pady=(14, 6))

        member_search_var = ctk.StringVar()

        ctk.CTkEntry(
            checkin_frame,
            textvariable=member_search_var,
            placeholder_text="🔍  Type member name or email to check in...",
            height=38,
            width=340
        ).pack(anchor="w", padx=20, pady=(0, 4))

        result_box = ctk.CTkFrame(checkin_frame, fg_color="transparent")
        result_box.pack(fill="x", padx=20, pady=(0, 14))

        def do_checkin(member):
            success, message = mark_attendance(member["user_id"])
            if success:
                messagebox.showinfo("Checked In", f"{member['full_name']}: {message}")
                member_search_var.set("")
                self._refresh_attendance_table()
            else:
                messagebox.showwarning("Already Checked In", f"{member['full_name']}: {message}")

        def refresh_search_results(*_):
            clear_frame(result_box)
            query = member_search_var.get().strip()
            if not query:
                return

            results = search_active_members(query)[:6]

            if not results:
                ctk.CTkLabel(
                    result_box, text="No active member found.", text_color=TEXT_GRAY
                ).pack(anchor="w", pady=4)
                return

            for m in results:
                row = ctk.CTkFrame(result_box, fg_color=BG_CARD2, corner_radius=8)
                row.pack(fill="x", pady=3)

                ctk.CTkLabel(
                    row,
                    text=f"{m['full_name']}   ({m['email']})",
                    text_color=TEXT_WHITE,
                    anchor="w"
                ).pack(side="left", padx=12, pady=8)

                ctk.CTkButton(
                    row,
                    text="✅ Check In",
                    width=110,
                    height=30,
                    fg_color=SUCCESS,
                    hover_color="#1E8E3E",
                    corner_radius=8,
                    command=lambda mem=m: do_checkin(mem)
                ).pack(side="right", padx=10, pady=6)

        member_search_var.trace_add("write", refresh_search_results)

        # ── Attendance log ───────────────────────────
        # (uses your actual `attendance` table, which stores one
        #  `check_in` DATETIME column rather than separate date/time)
        section_title(self.content, "Attendance Log")

        filter_row = ctk.CTkFrame(self.content, fg_color="transparent")
        filter_row.pack(fill="x", padx=20, pady=(0, 8))

        self.att_search_var = ctk.StringVar()
        self.att_date_var   = ctk.StringVar()

        ctk.CTkEntry(
            filter_row,
            textvariable=self.att_search_var,
            placeholder_text="🔍  Filter by name or email...",
            height=36,
            width=240
        ).pack(side="left", padx=(0, 10))

        ctk.CTkEntry(
            filter_row,
            textvariable=self.att_date_var,
            placeholder_text="Filter by date (YYYY-MM-DD)",
            height=36,
            width=200
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            filter_row,
            text="Apply Filter",
            height=36,
            fg_color=ACCENT,
            hover_color=SECONDARY,
            corner_radius=8,
            command=lambda: self._refresh_attendance_table()
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            filter_row,
            text="Clear",
            height=36,
            fg_color="transparent",
            border_width=1,
            border_color=TEXT_GRAY,
            text_color=TEXT_GRAY,
            corner_radius=8,
            command=lambda: self._clear_attendance_filter()
        ).pack(side="left")

        self.attendance_table_frame = ctk.CTkFrame(self.content, fg_color=BG_CARD, corner_radius=14)
        self.attendance_table_frame.pack(fill="both", expand=True, padx=20, pady=8)

        self._refresh_attendance_table()

    def _clear_attendance_filter(self):
        self.att_search_var.set("")
        self.att_date_var.set("")
        self._refresh_attendance_table()

    def _refresh_attendance_table(self):
        """Reload the attendance log table (used after check-in / filter)."""
        clear_frame(self.attendance_table_frame)

        search_query = self.att_search_var.get().strip() or None
        date_text    = self.att_date_var.get().strip()

        date_filter = None
        if date_text:
            try:
                date_filter = date.fromisoformat(date_text)
            except ValueError:
                ctk.CTkLabel(
                    self.attendance_table_frame,
                    text="⚠ Invalid date format. Please use YYYY-MM-DD.",
                    text_color=WARNING
                ).pack(pady=10)
                return

        records = get_all_attendance(search_query=search_query, date_filter=date_filter)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Attendance.Treeview",
            background=BG_CARD2,
            foreground=TEXT_WHITE,
            fieldbackground=BG_CARD2,
            rowheight=34,
            font=("Arial", 11)
        )
        style.configure(
            "Attendance.Treeview.Heading",
            background=SECONDARY,
            foreground=TEXT_WHITE,
            font=("Arial Bold", 11, "bold")
        )

        columns = ("Member", "Email", "Date", "Time")
        widths  = (180, 220, 110, 90)

        tree = ttk.Treeview(
            self.attendance_table_frame,
            columns=columns,
            show="headings",
            style="Attendance.Treeview"
        )

        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(col, width=width, anchor="w" if col in ("Member", "Email") else "center")

        for r in records:
            tree.insert(
                "", "end",
                values=(
                    r["full_name"],
                    r["email"],
                    r["check_in"].strftime("%Y-%m-%d"),
                    r["check_in"].strftime("%H:%M:%S")
                )
            )

        tree.pack(fill="both", expand=True, padx=5, pady=5)

        if not records:
            ctk.CTkLabel(
                self.attendance_table_frame,
                text="No attendance records found.",
                text_color=TEXT_GRAY
            ).pack(pady=20)


    def _generate_report(self):

        members  = get_all_members()
        payments = get_all_payments()
        renewals = get_renewal_history()
        attendance = get_all_attendance()

        filename = f"gym_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        doc = SimpleDocTemplate(filename)

        elements = []
        styles = getSampleStyleSheet()

        # Title
        title = Paragraph("SMART GYM MANAGEMENT REPORT", styles["Title"])
        elements.append(title)
        elements.append(Spacer(1, 12))

        # MEMBERS SECTION
        elements.append(Paragraph("Members List", styles["Heading2"]))

        member_data = [["ID", "Name", "Email", "Plan", "Status"]]

        for m in members:
            member_data.append([
                m["user_id"],
                m["full_name"],
                m["email"],
                m["plan_name"] or "-",
                (m["membership_status"] or "-").upper()
            ])

        member_table = Table(member_data)
        member_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.grey),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), 0.5, colors.black),
            ("BACKGROUND", (0,1), (-1,-1), colors.whitesmoke),
        ]))

        elements.append(member_table)
        elements.append(Spacer(1, 20))

        # PAYMENTS SECTION
        elements.append(Paragraph("Payment Records", styles["Heading2"]))

        payment_data = [["ID", "Member", "Amount", "Date", "Method", "Status"]]

        for p in payments:
            payment_data.append([
                p["payment_id"],
                p["full_name"],
                f"RM {p['amount']:.2f}",
                str(p["payment_date"]),
                p["payment_method"],
                p["status"]
            ])

        payment_table = Table(payment_data)
        payment_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkblue),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), 0.5, colors.black),
            ("BACKGROUND", (0,1), (-1,-1), colors.lightgrey),
        ]))

        elements.append(payment_table)
        elements.append(Spacer(1, 20))

        # RENEWALS SECTION
        elements.append(Paragraph("Renewal History", styles["Heading2"]))

        renewal_data = [["Member", "Plan", "Amount", "Renewed On", "New Expiry"]]

        for r in renewals:
            renewal_data.append([
                r["full_name"],
                r["plan_name"] or "-",
                f"RM {r['amount']:.2f}",
                str(r["payment_date"]),
                str(r["new_end_date"]) if r["new_end_date"] else "-"
            ])

        if len(renewal_data) == 1:
            renewal_data.append(["No renewals recorded yet.", "", "", "", ""])

        renewal_table = Table(renewal_data)
        renewal_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkgreen),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), 0.5, colors.black),
            ("BACKGROUND", (0,1), (-1,-1), colors.whitesmoke),
        ]))

        elements.append(renewal_table)
        elements.append(Spacer(1, 20))

        # ATTENDANCE SECTION
        elements.append(Paragraph("Attendance Log (most recent 50)", styles["Heading2"]))

        attendance_data = [["Member", "Date", "Time"]]

        for a in attendance[:50]:
            attendance_data.append([
                a["full_name"],
                a["check_in"].strftime("%Y-%m-%d"),
                a["check_in"].strftime("%H:%M:%S")
            ])

        if len(attendance_data) == 1:
            attendance_data.append(["No attendance recorded yet.", "", ""])

        attendance_table = Table(attendance_data)
        attendance_table.setStyle(TableStyle([
            ("BACKGROUND", (0,0), (-1,0), colors.darkorange),
            ("TEXTCOLOR", (0,0), (-1,0), colors.white),
            ("GRID", (0,0), (-1,-1), 0.5, colors.black),
            ("BACKGROUND", (0,1), (-1,-1), colors.whitesmoke),
        ]))

        elements.append(attendance_table)

        # Build PDF
        doc.build(elements)

        messagebox.showinfo(
            "Report Generated",
            f"Report saved successfully:\n{filename}"
        )

    # ── Mini Table (Dashboard) ────────────────────────────

    def _build_mini_table(self, parent):
        """Small read-only table shown on dashboard."""
        members = get_all_members()[:5]  # show only 5 recent

        style = ttk.Style()
        style.configure("Mini.Treeview",
                        background=BG_CARD2,
                        foreground=TEXT_WHITE,
                        fieldbackground=BG_CARD2,
                        rowheight=30,
                        font=("Arial", 11))
        style.configure("Mini.Treeview.Heading",
                        background=SECONDARY,
                        foreground=TEXT_WHITE,
                        font=("Arial", 11, "bold"))

        columns = ("Name", "Email", "Plan", "Status")
        widths  = (180, 220, 110, 90)

        tree = ttk.Treeview(
            parent,
            columns=columns,
            show="headings",
            style="Mini.Treeview",
            height=min(len(members), 5)
        )

        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            tree.column(
                col,
                width=width,
                anchor="w" if col in ("Name", "Email") else "center"
            )

        for member in members:
            status = (member["membership_status"] or "N/A").upper()
            tree.insert(
                "", "end",
                values=(
                    member["full_name"],
                    member["email"],
                    member["plan_name"] or "N/A",
                    status
                )
            )

        tree.pack(fill="x", padx=20, pady=(0, 20))