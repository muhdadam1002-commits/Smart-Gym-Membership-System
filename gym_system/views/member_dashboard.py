import customtkinter as ctk
from model import get_member_profile, get_payment_history, get_attendance_by_member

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


class MemberDashboard(ctk.CTkFrame):
    def __init__(self, parent, user, on_logout):
        """
        parent    = main window
        user      = logged in member data (dict)
        on_logout = function to call when logout clicked
        """
        super().__init__(parent, fg_color=BG_DARK)
        self.pack(fill="both", expand=True)

        self.user      = user
        self.on_logout = on_logout

        self._build()

    def _build(self):
        """Build the full member dashboard screen."""

       
        header = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=0,
            height=70
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="💪  SMART GYM  —  Member Portal",
            font=("Arial Black", 16, "bold"),
            text_color=PRIMARY
        ).pack(side="left", padx=24, pady=18)

        ctk.CTkButton(
            header,
            text="Logout",
            width=90,
            height=34,
            fg_color="transparent",
            border_width=1,
            border_color=PRIMARY,
            text_color=PRIMARY,
            hover_color="#3D0000",
            command=self.on_logout
        ).pack(side="right", padx=20)

      
        scroll = ctk.CTkScrollableFrame(self, fg_color=BG_DARK)
        scroll.pack(fill="both", expand=True)

        # Get member profile from database
        profile  = get_member_profile(self.user["user_id"])
        payments = get_payment_history(self.user["user_id"])

        # If no profile found
        if not profile:
            ctk.CTkLabel(
                scroll,
                text="No membership data found.\nPlease contact admin.",
                font=("Arial", 14),
                text_color=TEXT_GRAY,
                justify="center"
            ).pack(pady=80)
            return

       
        ctk.CTkLabel(
            scroll,
            text=f"Hello, {profile['full_name']} 👋",
            font=("Arial Black", 22, "bold"),
            text_color=TEXT_WHITE
        ).pack(anchor="w", padx=28, pady=(24, 2))

        ctk.CTkLabel(
            scroll,
            text=profile["email"],
            font=("Arial", 12),
            text_color=TEXT_GRAY
        ).pack(anchor="w", padx=28)

      
        # Card color based on plan
        card_colors = {
            "Basic":    "#1A1A2E",
            "Standard": "#0F3460",
            "Premium":  "#2D1B00",
        }
        card_color = card_colors.get(profile["plan_name"], BG_CARD)

        card = ctk.CTkFrame(scroll, fg_color=card_color, corner_radius=18)
        card.pack(fill="x", padx=28, pady=20)

        # Plan badge color
        badge_colors = {
            "Basic":    "#888888",
            "Standard": ACCENT,
            "Premium":  "#FFD700",
        }
        badge_color = badge_colors.get(profile["plan_name"], ACCENT)

       
        top_row = ctk.CTkFrame(card, fg_color="transparent")
        top_row.pack(fill="x", padx=24, pady=(20, 6))

        ctk.CTkLabel(
            top_row,
            text=f"🏅  {profile['plan_name'].upper()} PLAN",
            font=("Arial Black", 17, "bold"),
            text_color=badge_color
        ).pack(side="left")

        # Membership status badge
        status     = (profile["membership_status"] or "").upper()
        status_color = SUCCESS if status == "ACTIVE" else PRIMARY

        ctk.CTkLabel(
            top_row,
            text=f"●  {status}",
            font=("Arial Bold", 13, "bold"),
            text_color=status_color
        ).pack(side="right")

       
        info_row = ctk.CTkFrame(card, fg_color="transparent")
        info_row.pack(fill="x", padx=24, pady=8)

        days = profile["days_remaining"]

        # Color for days remaining
        if days is None:
            days_text  = "N/A"
            days_color = TEXT_WHITE
        elif days < 0:
            days_text  = "EXPIRED"
            days_color = PRIMARY
        elif days <= 7:
            days_text  = f"{days} days"
            days_color = WARNING
        else:
            days_text  = f"{days} days"
            days_color = SUCCESS

        # Info items data
        info_items = [
            ("Monthly Price",  f"RM {profile['price']:.2f}", TEXT_WHITE),
            ("Start Date",     str(profile["start_date"]),   TEXT_WHITE),
            ("End Date",       str(profile["end_date"]),     TEXT_WHITE),
            ("Days Remaining", days_text,                    days_color),
        ]

        for col, (label, value, color) in enumerate(info_items):
            info_row.columnconfigure(col, weight=1)

            item = ctk.CTkFrame(info_row, fg_color="transparent")
            item.grid(row=0, column=col, padx=16, pady=4, sticky="w")

            ctk.CTkLabel(
                item,
                text=label,
                font=("Arial", 11),
                text_color=TEXT_GRAY
            ).pack(anchor="w")

            ctk.CTkLabel(
                item,
                text=value,
                font=("Arial Bold", 15, "bold"),
                text_color=color
            ).pack(anchor="w")

       
        if days is not None and 0 <= days <= 7:
            ctk.CTkLabel(
                card,
                text=f"⚠️  Your membership expires in {days} day(s)! "
                     f"Please contact admin to renew.",
                font=("Arial Bold", 12, "bold"),
                text_color=WARNING,
                fg_color="#3D2000",
                corner_radius=8
            ).pack(fill="x", padx=24, pady=(0, 6))

        if days is not None and days < 0:
            ctk.CTkLabel(
                card,
                text="❌  Your membership has expired. "
                     "Please contact admin to renew.",
                font=("Arial Bold", 12, "bold"),
                text_color=PRIMARY,
                fg_color="#3D0000",
                corner_radius=8
            ).pack(fill="x", padx=24, pady=(0, 6))

      
        if profile["benefits"]:
            benefits_list = profile["benefits"].split(",")

            ctk.CTkLabel(
                card,
                text="What's included in your plan:",
                font=("Arial Bold", 13, "bold"),
                text_color=TEXT_WHITE
            ).pack(anchor="w", padx=24, pady=(12, 4))

            for benefit in benefits_list:
                ctk.CTkLabel(
                    card,
                    text=f"✅  {benefit.strip()}",
                    font=("Arial", 12),
                    text_color=TEXT_GRAY
                ).pack(anchor="w", padx=32, pady=1)

            ctk.CTkFrame(
                card,
                height=16,
                fg_color="transparent"
            ).pack()  # bottom spacing

      
        summary = ctk.CTkFrame(scroll, fg_color=BG_CARD, corner_radius=14)
        summary.pack(fill="x", padx=28, pady=(0, 28))

        ctk.CTkLabel(
            summary,
            text="My Information",
            font=("Arial Bold", 14, "bold"),
            text_color=TEXT_WHITE
        ).pack(anchor="w", padx=20, pady=(16, 8))

        # Member details
        details = [
            ("👤  Full Name",  profile["full_name"]),
            ("📧  Email",      profile["email"]),
            ("📞  Phone",      self.user.get("phone") or "Not provided"),
            ("⚧   Gender",     profile.get("gender") or "Not provided"),
        ]

        for label, value in details:
            row = ctk.CTkFrame(summary, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=3)

            ctk.CTkLabel(
                row,
                text=label,
                width=140,
                anchor="w",
                font=("Arial", 12),
                text_color=TEXT_GRAY
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=value,
                font=("Arial", 12),
                text_color=TEXT_WHITE
            ).pack(side="left")

        ctk.CTkFrame(
            summary,
            height=12,
            fg_color="transparent"
        ).pack()  # bottom spacing

        # ── Payment History ───────────────────────────
        history = ctk.CTkFrame(
            scroll,
            fg_color=BG_CARD,
            corner_radius=14
        )
        history.pack(fill="x", padx=28, pady=(0,25))

        ctk.CTkLabel(
            history,
            text="💳 Payment History",
            font=("Arial Black",16,"bold"),
            text_color=TEXT_WHITE
        ).pack(anchor="w", padx=20, pady=(15,10))

        pay_header = ctk.CTkFrame(history, fg_color=BG_CARD2)
        pay_header.pack(fill="x", padx=20)

        titles = [
            ("Date",120),
            ("Amount",100),
            ("Method",150),
            ("Status",100)
        ]

        for title, width in titles:
            ctk.CTkLabel(
                pay_header,
                text=title,
                width=width,
                anchor="w",
                font=("Arial Bold",12,"bold"),
                text_color=TEXT_WHITE
            ).pack(side="left", padx=5, pady=8)
        
        if payments:

            for payment in payments:

                row = ctk.CTkFrame(history, fg_color="transparent")
                row.pack(fill="x", padx=20)

                values = [
                    payment["payment_date"],
                    f"RM {payment['amount']:.2f}",
                    payment["payment_method"],
                    payment["status"]
                ]

                widths = [120,100,150,100]

                for value, width in zip(values, widths):

                    color = SUCCESS if value == "Paid" else TEXT_WHITE

                    ctk.CTkLabel(
                        row,
                        text=str(value),
                        width=width,
                        anchor="w",
                        text_color=color
                    ).pack(side="left", padx=5, pady=6)

        else:

            ctk.CTkLabel(
                history,
                text="No payment history found.",
                text_color=TEXT_GRAY
            ).pack(pady=15)

        # ── My Attendance ─────────────────────────────
        attendance_records = get_attendance_by_member(self.user["user_id"])

        attendance_card = ctk.CTkFrame(
            scroll,
            fg_color=BG_CARD,
            corner_radius=14
        )
        attendance_card.pack(fill="x", padx=28, pady=(0, 28))

        ctk.CTkLabel(
            attendance_card,
            text="🗓  My Attendance",
            font=("Arial Black", 16, "bold"),
            text_color=TEXT_WHITE
        ).pack(anchor="w", padx=20, pady=(15, 10))

        if attendance_records:
            att_header = ctk.CTkFrame(attendance_card, fg_color=BG_CARD2)
            att_header.pack(fill="x", padx=20)

            for title, width in [("Date", 160), ("Time", 160)]:
                ctk.CTkLabel(
                    att_header,
                    text=title,
                    width=width,
                    anchor="w",
                    font=("Arial Bold", 12, "bold"),
                    text_color=TEXT_WHITE
                ).pack(side="left", padx=5, pady=8)

            for record in attendance_records[:10]:  # most recent 10
                row = ctk.CTkFrame(attendance_card, fg_color="transparent")
                row.pack(fill="x", padx=20)

                ctk.CTkLabel(
                    row,
                    text=f"✅  {record['check_in_date']}",
                    width=160,
                    anchor="w",
                    font=("Arial", 12),
                    text_color=TEXT_WHITE
                ).pack(side="left", padx=5, pady=6)

                ctk.CTkLabel(
                    row,
                    text=str(record["check_in_time"]),
                    width=160,
                    anchor="w",
                    font=("Arial", 12),
                    text_color=TEXT_GRAY
                ).pack(side="left", padx=5, pady=6)

            ctk.CTkFrame(
                attendance_card, height=12, fg_color="transparent"
            ).pack()  # bottom spacing

        else:
            ctk.CTkLabel(
                attendance_card,
                text="No attendance recorded yet. Check in with the admin at the front desk!",
                text_color=TEXT_GRAY
            ).pack(pady=(0, 16))
