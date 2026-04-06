"""User Profile Dialog - Modern Clean Design"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime


class ProfileDialog:
    """Modern Profile Dialog with clean UI"""
    
    def __init__(self, parent, api_client, colors):
        self.api_client = api_client
        self.colors = colors
        
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("My Profile")
        self.dialog.geometry("780x650")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Modern colors
        self.bg = "#1e2433"
        self.card = "#2f3847"
        self.card_inner = "#3a4456"
        self.text = "#f5f7fa"
        self.muted = "#a0aec0"
        self.accent = "#5ba4ff"
        
        self.dialog.configure(fg_color=self.bg)
        
        self.dialog.update_idletasks()
        try:
            x = (self.dialog.winfo_screenwidth() - 780) // 2
            y = (self.dialog.winfo_screenheight() - 650) // 2
            self.dialog.geometry(f"+{x}+{y}")
        except: pass
        
        # Escape to close
        self.dialog.bind('<Escape>', lambda e: self.dialog.destroy())
            
        self.setup_ui()
        self.load_data()
    
    def setup_ui(self):
        # Header
        header = ctk.CTkFrame(self.dialog, fg_color="transparent", height=55)
        header.pack(fill="x", padx=28, pady=(20, 12))
        
        ctk.CTkLabel(header, text="My Profile", 
                     font=("Segoe UI", 22, "bold"), 
                     text_color=self.text).pack(side="left")
        
        ctk.CTkButton(header, text="Close", width=80, height=34,
                      fg_color=self.card, border_width=0,
                      text_color=self.muted, hover_color=self.card_inner,
                      corner_radius=8, font=("Segoe UI", 12),
                      command=self.dialog.destroy).pack(side="right")

        # Scrollable content
        self.scroll = ctk.CTkScrollableFrame(self.dialog, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True, padx=12, pady=12)

    def load_data(self):
        try:
            profile = self.api_client.get_my_profile()
            if not profile or 'employeeCode' not in profile:
                messagebox.showerror("Error", "Could not load profile")
                self.dialog.destroy()
                return

            today_status = self.api_client.get_today_status()
            stats = self.api_client.get_statistics()

            self.render_info_card(profile)
            self.render_today_status(today_status)
            self.render_stats_grid(stats, today_status)

        except Exception as e:
            messagebox.showerror("Error", f"Failed: {e}")
            self.dialog.destroy()

    def render_info_card(self, profile):
        card = ctk.CTkFrame(self.scroll, fg_color=self.card, corner_radius=12)
        card.pack(fill="x", padx=18, pady=10)
        
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=24, pady=24)
        
        # Avatar
        initial = profile.get('fullName', 'U')[0].upper()
        avatar = ctk.CTkFrame(inner, width=70, height=70, corner_radius=35, fg_color=self.accent)
        avatar.pack(side="left", padx=(0, 20))
        avatar.pack_propagate(False)
        ctk.CTkLabel(avatar, text=initial, font=("Segoe UI", 28, "bold"), 
                     text_color="white").place(relx=0.5, rely=0.5, anchor="center")
        
        # Info
        info = ctk.CTkFrame(inner, fg_color="transparent")
        info.pack(side="left", fill="y")
        
        ctk.CTkLabel(info, text=profile.get('fullName', 'Unknown'), 
                     font=("Segoe UI", 20, "bold"), text_color=self.text).pack(anchor="w")
        
        pos = profile.get('position', {})
        dept = profile.get('department', {})
        pos_name = pos.get('name', 'N/A') if isinstance(pos, dict) else pos or 'N/A'
        dept_name = dept.get('name', 'N/A') if isinstance(dept, dict) else dept or 'N/A'
        
        ctk.CTkLabel(info, text=f"{pos_name}  |  {dept_name}", 
                     font=("Segoe UI", 12), text_color=self.muted).pack(anchor="w")
        
        ctk.CTkLabel(info, text=f"ID: {profile.get('employeeCode', 'N/A')}", 
                     font=("Segoe UI", 11), text_color="#718096").pack(anchor="w", pady=(6,0))

        # Right details
        details = ctk.CTkFrame(inner, fg_color="transparent")
        details.pack(side="right", padx=20)
        
        self._add_detail(details, "Email", profile.get('email', 'N/A'))
        self._add_detail(details, "Phone", profile.get('phoneNumber', 'N/A'))
        
        level = profile.get('jobLevel', {})
        level_name = level.get('name', 'N/A') if isinstance(level, dict) else level or 'N/A'
        self._add_detail(details, "Level", level_name)

    def render_today_status(self, status):
        card = ctk.CTkFrame(self.scroll, fg_color=self.card, corner_radius=12)
        card.pack(fill="x", padx=18, pady=10)
        
        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(18, 10))
        
        ctk.CTkLabel(header, text="TODAY", 
                     font=("Segoe UI", 11, "bold"), text_color=self.muted).pack(side="left")
        
        status_text = status.get('statusDisplay', 'N/A')
        status_color = self._get_status_color(status.get('statusColor', 'gray'))
        
        ctk.CTkLabel(header, text=status_text.upper(), 
                     font=("Segoe UI", 11, "bold"),
                     text_color=status_color).pack(side="right")

        # Time boxes
        time_row = ctk.CTkFrame(card, fg_color="transparent")
        time_row.pack(fill="x", padx=24, pady=14)
        
        check_in = self._format_time(status.get('checkInTime'))
        check_out = self._format_time(status.get('checkOutTime'))
        
        self._add_time_box(time_row, "In", check_in, "left")
        ctk.CTkLabel(time_row, text="->", font=("Segoe UI", 18), 
                     text_color="#505d72").pack(side="left", padx=20)
        self._add_time_box(time_row, "Out", check_out, "left")

        # Progress
        percent = status.get('workPercentage', 0)
        prog_frame = ctk.CTkFrame(card, fg_color="transparent")
        prog_frame.pack(fill="x", padx=24, pady=(0, 18))
        
        ctk.CTkLabel(prog_frame, text=f"Progress: {percent}%", 
                     font=("Segoe UI", 11), text_color="#718096").pack(anchor="w", pady=(0, 6))
        
        progress = ctk.CTkProgressBar(prog_frame, height=8, corner_radius=4)
        progress.set(min(percent / 100, 1.0))
        progress.configure(progress_color=status_color)
        progress.pack(fill="x")

    def render_stats_grid(self, stats, today_status):
        card = ctk.CTkFrame(self.scroll, fg_color=self.card, corner_radius=12)
        card.pack(fill="x", padx=18, pady=10)

        ctk.CTkLabel(card, text=f"STATISTICS ({stats.get('month')}/{stats.get('year')})", 
                     font=("Segoe UI", 11, "bold"), text_color=self.muted).pack(anchor="w", padx=24, pady=(18, 14))

        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(fill="x", padx=20, pady=(0, 18))

        total_ot_minutes = int(stats.get('totalOtHours', 0) * 60)
        ot_display = self._format_ot(total_ot_minutes)

        today_ot_minutes = today_status.get('otMinutes', 0) or 0
        today_ot_display = self._format_ot(today_ot_minutes)

        # Row 1
        self._add_stat(grid, "Total Days", str(stats.get('totalDays', 0)), 0, 0)
        self._add_stat(grid, "On Time", str(stats.get('onTimeDays', 0)), 0, 1, "#5ce89e")
        self._add_stat(grid, "Late", str(stats.get('lateDays', 0)), 0, 2, "#ffcb4d")

        # Row 2
        self._add_stat(grid, "Early Leave", str(stats.get('earlyLeaveDays', 0)), 1, 0, "#ff7b7b")
        self._add_stat(grid, "OT Time (Month)", ot_display, 1, 1, "#b49aff")
        self._add_stat(grid, "OT Today", today_ot_display, 1, 2, "#f472b6")

        # Row 3 (Performance)
        perf_row = ctk.CTkFrame(grid, fg_color="transparent")
        perf_row.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(10,0))
        ctk.CTkLabel(perf_row, text="Performance", font=("Segoe UI", 11), text_color="#718096").pack(side="left")
        ctk.CTkLabel(perf_row, text=f"{stats.get('performancePercent', 0)}%", font=("Segoe UI", 20, "bold"), text_color=self.text).pack(side="left", padx=(10,0))

        for i in range(3):
            grid.grid_columnconfigure(i, weight=1)

    # Helpers
    def _add_detail(self, parent, label, value):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=2)
        ctk.CTkLabel(row, text=f"{label}:", width=55, anchor="w", 
                     font=("Segoe UI", 11), text_color="#718096").pack(side="left")
        ctk.CTkLabel(row, text=value, anchor="w", 
                     font=("Segoe UI", 11, "bold"), text_color=self.text).pack(side="left")

    def _add_time_box(self, parent, label, value, side):
        box = ctk.CTkFrame(parent, fg_color=self.card_inner, corner_radius=8)
        box.pack(side=side)
        ctk.CTkLabel(box, text=label, font=("Segoe UI", 10), text_color="#718096").pack(pady=(10,0))
        ctk.CTkLabel(box, text=value, font=("Segoe UI", 16, "bold"), text_color=self.text).pack(pady=(0,10), padx=24)

    def _add_stat(self, parent, label, value, row, col, color=None):
        box = ctk.CTkFrame(parent, fg_color="transparent")
        box.grid(row=row, column=col, sticky="ew", pady=10)
        ctk.CTkLabel(box, text=label, font=("Segoe UI", 11), text_color="#718096").pack()
        ctk.CTkLabel(box, text=value, font=("Segoe UI", 20, "bold"), 
                     text_color=color or self.text).pack()

    def _get_status_color(self, name):
        return {'green': '#5ce89e', 'orange': '#ffcb4d', 'red': '#ff7b7b'}.get(name, '#a0aec0')

    def _format_time(self, t):
        if not t: return "--:--"
        try:
            if 'T' in t: return t.split('T')[1][:5]
            return t[:5]
        except: return t
    
    def _format_ot(self, mins):
        if mins <= 0: return "0m"
        h, m = mins // 60, mins % 60
        return f"{h}h {m}m" if h > 0 else f"{m}m"


def show_profile_dialog(parent, api_client, colors):
    ProfileDialog(parent, api_client, colors)
