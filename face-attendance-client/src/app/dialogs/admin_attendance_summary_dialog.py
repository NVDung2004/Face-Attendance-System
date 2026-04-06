"""Admin Attendance Summary Dialog - Modern UI"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime, date
import threading
from typing import Dict, Any, List, Optional


class AdminAttendanceSummaryDialog:
    """Modern Admin Attendance Summary with Visual Stats"""
    
    def __init__(self, parent, api_client, colors=None):
        self.api_client = api_client
        self.colors = colors if colors else {}
        self.day_results: List[Dict[str, Any]] = []
        self.month_results: List[Dict[str, Any]] = []
        self.search_day = ctk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.search_month = ctk.StringVar(value=date.today().strftime("%Y-%m"))
        
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Attendance Summary")
        self.dialog.geometry("950x650")
        
        # Modern colors
        self.bg_dark = self.colors.get('bg_dark', "#1e2433")
        self.bg_card = self.colors.get('bg_card', "#2f3847")
        self.bg_light = self.colors.get('bg_card_light', "#3a4456")
        self.accent_blue = self.colors.get('accent_blue', "#5ba4ff")
        self.accent_green = self.colors.get('accent_green', "#5ce89e")
        self.accent_red = self.colors.get('accent_red', "#ff7b7b")
        self.accent_orange = self.colors.get('accent_orange', "#ffcb4d")
        self.accent_purple = self.colors.get('accent_purple', "#b49aff")
        self.text_primary = self.colors.get('text_primary', "#f5f7fa")
        self.text_secondary = self.colors.get('text_secondary', "#a0aec0")
        self.text_muted = self.colors.get('text_muted', "#718096")
        self.border_color = self.colors.get('border', "#404a5c")
        
        self.dialog.configure(fg_color=self.bg_dark)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        self.dialog.bind('<Escape>', lambda e: self.dialog.destroy())
        
        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() - 950) // 2
        y = (self.dialog.winfo_screenheight() - 650) // 2
        self.dialog.geometry(f"+{x}+{y}")
        
        self.setup_ui()
        self.load_day_data(initial=True)
        self.load_month_data(initial=True)
    
    def setup_ui(self):
        # Header
        header = ctk.CTkFrame(self.dialog, fg_color=self.bg_card, corner_radius=0, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        header_content = ctk.CTkFrame(header, fg_color="transparent")
        header_content.pack(fill="both", expand=True, padx=28, pady=18)
        
        ctk.CTkLabel(header_content, text="Attendance Summary", 
                     font=("Segoe UI", 24, "bold"), 
                     text_color=self.text_primary).pack(side="left")
        
        # Live badge
        badge = ctk.CTkFrame(header_content, fg_color=self.accent_blue, corner_radius=16)
        badge.pack(side="right")
        ctk.CTkLabel(badge, text="Live Data", font=("Segoe UI", 11, "bold"),
                    text_color="white").pack(padx=14, pady=6)
        
        # Tabs
        self.tabs = ctk.CTkTabview(self.dialog, fg_color=self.bg_dark,
                                   segmented_button_fg_color=self.bg_card,
                                   segmented_button_selected_color=self.accent_blue,
                                   segmented_button_selected_hover_color="#4a93ee",
                                   text_color=self.text_primary,
                                   segmented_button_unselected_color=self.bg_light,
                                   segmented_button_unselected_hover_color="#434f63")
        self.tabs.pack(fill="both", expand=True, padx=24, pady=18)
        
        day_tab = self.tabs.add("By Day")
        month_tab = self.tabs.add("By Month")
        
        self.setup_day_tab(day_tab)
        self.setup_month_tab(month_tab)
    
    def setup_day_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Search bar
        search = ctk.CTkFrame(tab, fg_color=self.bg_card, corner_radius=12, 
                             border_width=1, border_color=self.border_color)
        search.grid(row=0, column=0, sticky="ew", padx=16, pady=16)
        
        ctk.CTkLabel(search, text="Date:", font=("Segoe UI", 13, "bold"), 
                    text_color=self.text_primary).pack(side="left", padx=(20, 12), pady=14)
        
        self.day_entry = ctk.CTkEntry(search, textvariable=self.search_day, 
                                      width=160, height=38,
                                      fg_color=self.bg_light, text_color=self.text_primary,
                                      font=("Segoe UI", 13), border_color=self.accent_blue,
                                      border_width=1, corner_radius=8)
        self.day_entry.pack(side="left", pady=14)
        self.day_entry.bind("<Return>", lambda e: self.handle_day_search())
        
        ctk.CTkLabel(search, text="YYYY-MM-DD", font=("Segoe UI", 11), 
                    text_color=self.text_muted).pack(side="left", padx=10)
        
        ctk.CTkButton(search, text="Search", width=100, height=38,
                     fg_color=self.accent_blue, hover_color="#4a93ee",
                     font=("Segoe UI", 12, "bold"), corner_radius=8,
                     command=self.handle_day_search).pack(side="left", padx=(10, 20), pady=14)
        
        # Results container
        self.day_scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        self.day_scroll.grid(row=1, column=0, sticky="nsew", padx=12, pady=8)
    
    def setup_month_tab(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)
        
        # Search bar
        search = ctk.CTkFrame(tab, fg_color=self.bg_card, corner_radius=12,
                             border_width=1, border_color=self.border_color)
        search.grid(row=0, column=0, sticky="ew", padx=16, pady=16)
        
        ctk.CTkLabel(search, text="Month:", font=("Segoe UI", 13, "bold"),
                    text_color=self.text_primary).pack(side="left", padx=(20, 12), pady=14)
        
        self.month_entry = ctk.CTkEntry(search, textvariable=self.search_month,
                                        width=160, height=38,
                                        fg_color=self.bg_light, text_color=self.text_primary,
                                        font=("Segoe UI", 13), border_color=self.accent_blue,
                                        border_width=1, corner_radius=8)
        self.month_entry.pack(side="left", pady=14)
        self.month_entry.bind("<Return>", lambda e: self.handle_month_search())
        
        ctk.CTkLabel(search, text="YYYY-MM", font=("Segoe UI", 11),
                    text_color=self.text_muted).pack(side="left", padx=10)
        
        ctk.CTkButton(search, text="Search", width=100, height=38,
                     fg_color=self.accent_blue, hover_color="#4a93ee",
                     font=("Segoe UI", 12, "bold"), corner_radius=8,
                     command=self.handle_month_search).pack(side="left", padx=(10, 20), pady=14)
        
        # Results container
        self.month_scroll = ctk.CTkScrollableFrame(tab, fg_color="transparent")
        self.month_scroll.grid(row=1, column=0, sticky="nsew", padx=12, pady=8)
    
    def handle_day_search(self):
        date_str = self.search_day.get().strip()
        if not self.validate_date(date_str):
            messagebox.showwarning("Invalid Date", "Please use YYYY-MM-DD format.")
            return
        self.load_day_data(date_str)
    
    def handle_month_search(self):
        month_str = self.search_month.get().strip()
        if not self.validate_month(month_str):
            messagebox.showwarning("Invalid Month", "Please use YYYY-MM format.")
            return
        self.load_month_data(month_str)
    
    def validate_date(self, date_str: str) -> bool:
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False
    
    def validate_month(self, month_str: str) -> bool:
        try:
            datetime.strptime(month_str, "%Y-%m")
            return True
        except ValueError:
            return False
    
    def load_day_data(self, search_date: Optional[str] = None, initial: bool = False):
        for w in self.day_scroll.winfo_children():
            w.destroy()
        loading = ctk.CTkLabel(self.day_scroll, text="Loading...", 
                               font=("Segoe UI", 14), text_color=self.accent_blue)
        loading.pack(pady=50)
        threading.Thread(target=self.fetch_day_data, args=(search_date, loading), daemon=True).start()
    
    def load_month_data(self, search_month: Optional[str] = None, initial: bool = False):
        for w in self.month_scroll.winfo_children():
            w.destroy()
        loading = ctk.CTkLabel(self.month_scroll, text="Loading...",
                               font=("Segoe UI", 14), text_color=self.accent_blue)
        loading.pack(pady=50)
        threading.Thread(target=self.fetch_month_data, args=(search_month, loading), daemon=True).start()
    
    def fetch_day_data(self, search_date, loading_widget):
        try:
            date_param = search_date if search_date and self.validate_date(search_date) else None
            self.day_results = self.api_client.get_attendance_detail_by_day(date_param) if date_param else []
            self.dialog.after(0, lambda: self.render_day_results(loading_widget))
        except Exception as e:
            self.dialog.after(0, lambda: messagebox.showerror("API Error", f"Failed to load:\n{str(e)}"))
            self.day_results = []
            self.dialog.after(0, lambda: self.render_day_results(loading_widget))
    
    def fetch_month_data(self, search_month, loading_widget):
        try:
            month_param = search_month if search_month and self.validate_month(search_month) else None
            if month_param:
                year, month = map(int, month_param.split('-'))
                self.month_results = self.api_client.get_attendance_detail_by_month(year, month)
            else:
                self.month_results = []
            self.dialog.after(0, lambda: self.render_month_results(loading_widget))
        except Exception as e:
            self.dialog.after(0, lambda: messagebox.showerror("API Error", f"Failed to load:\n{str(e)}"))
            self.month_results = []
            self.dialog.after(0, lambda: self.render_month_results(loading_widget))
    
    def render_day_results(self, loading_widget):
        loading_widget.destroy()
        
        if not self.day_results:
            self.render_empty(self.day_scroll, "No data found", "Try searching a different date")
            return
        
        for result in self.day_results:
            self.create_day_card(self.day_scroll, result)
    
    def render_month_results(self, loading_widget):
        loading_widget.destroy()
        summary = {}
        for log in self.month_results:
            code = log.get('employeeCode', '---')
            if code not in summary:
                summary[code] = {
                    'fullName': log.get('fullName', '---'),
                    'employeeCode': code,
                    'department': log.get('department', '---'),
                    'late_days': 0, 'on_time_days': 0, 'full_time_days': 0,
                    'absent_days': 0, 'ot_minutes': 0, 'total_days': 0
                }
            status = log.get('attendanceStatus', log.get('status', '---'))
            if status == 'LATE': summary[code]['late_days'] += 1
            elif status == 'ON_TIME': summary[code]['on_time_days'] += 1
            elif status == 'FULL_TIME': summary[code]['full_time_days'] += 1
            elif status == 'ABSENT': summary[code]['absent_days'] += 1
            summary[code]['ot_minutes'] += log.get('otMinutes', 0) or 0
            summary[code]['total_days'] += 1
        
        if not summary:
            self.render_empty(self.month_scroll, "No data found", "Try searching a different month")
            return
        for data in summary.values():
            self.create_month_card(self.month_scroll, data)
    
    def render_empty(self, container, text, subtext):
        frame = ctk.CTkFrame(container, fg_color="transparent")
        frame.pack(expand=True, fill="both", pady=60)
        
        card = ctk.CTkFrame(frame, fg_color=self.bg_card, corner_radius=16)
        card.pack(pady=20, padx=40)
        
        ctk.CTkLabel(card, text=text, font=("Segoe UI", 18, "bold"), 
                    text_color=self.text_primary).pack(pady=(28, 8), padx=50)
        ctk.CTkLabel(card, text=subtext, font=("Segoe UI", 12), 
                    text_color=self.text_muted).pack(pady=(0, 28), padx=50)
    
    def create_day_card(self, container, data):
        card = ctk.CTkFrame(container, fg_color=self.bg_card, corner_radius=10,
                           border_width=1, border_color=self.border_color, height=85)
        card.pack(fill="x", pady=5, padx=8)
        card.pack_propagate(False)
        
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=20, pady=14)
        
        # Left: Info
        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True)
        
        top_row = ctk.CTkFrame(left, fg_color="transparent")
        top_row.pack(anchor="w", pady=(0, 6))
        
        ctk.CTkLabel(top_row, text=data.get('fullName', '---'),
                    font=("Segoe UI", 14, "bold"), text_color=self.text_primary).pack(side="left")
        
        code_badge = ctk.CTkFrame(top_row, fg_color=self.bg_light, corner_radius=4)
        code_badge.pack(side="left", padx=10)
        ctk.CTkLabel(code_badge, text=data.get('employeeCode', '---'),
                    font=("Segoe UI", 10), text_color=self.text_secondary).pack(padx=8, pady=2)
        
        bottom_row = ctk.CTkFrame(left, fg_color="transparent")
        bottom_row.pack(anchor="w")
        
        dept_badge = ctk.CTkFrame(bottom_row, fg_color=self.accent_purple, corner_radius=4)
        dept_badge.pack(side="left")
        ctk.CTkLabel(dept_badge, text=data.get('department', '---'),
                    font=("Segoe UI", 11, "bold"), text_color="white").pack(padx=10, pady=3)
        
        status = data.get('attendanceStatus', data.get('status', '---'))
        status_map = {
            "ON_TIME": ("On Time", self.accent_green),
            "LATE": ("Late", self.accent_orange),
            "ABSENT": ("Absent", self.accent_red),
            "FULL_TIME": ("Full Time", self.accent_green)
        }
        s_text, color = status_map.get(status, (status, self.text_muted))
        
        status_badge = ctk.CTkFrame(bottom_row, fg_color=self.bg_light, corner_radius=4)
        status_badge.pack(side="left", padx=10)
        ctk.CTkLabel(status_badge, text=s_text, font=("Segoe UI", 11, "bold"),
                    text_color=color).pack(padx=10, pady=3)
        
        # Right: Times
        right = ctk.CTkFrame(content, fg_color="transparent")
        right.pack(side="right")
        
        times_frame = ctk.CTkFrame(right, fg_color="transparent")
        times_frame.pack()
        
        in_time = self.format_time(data.get('checkInTime'))
        out_time = self.format_time(data.get('checkOutTime'))
        
        in_badge = ctk.CTkFrame(times_frame, fg_color=self.bg_light, corner_radius=6, width=90)
        in_badge.pack(side="left", padx=4)
        in_badge.pack_propagate(False)
        ctk.CTkLabel(in_badge, text=f"In: {in_time}", font=("Segoe UI", 12, "bold"),
                    text_color=self.text_primary).pack(pady=10)
        
        out_badge = ctk.CTkFrame(times_frame, fg_color=self.bg_light, corner_radius=6, width=90)
        out_badge.pack(side="left", padx=4)
        out_badge.pack_propagate(False)
        ctk.CTkLabel(out_badge, text=f"Out: {out_time}", font=("Segoe UI", 12, "bold"),
                    text_color=self.text_primary).pack(pady=10)
    
    def create_month_card(self, container, data):
        card = ctk.CTkFrame(container, fg_color=self.bg_card, corner_radius=12,
                           border_width=1, border_color=self.border_color)
        card.pack(fill="x", pady=8, padx=8)
        
        # Header
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=14)
        
        ctk.CTkLabel(header, text=data.get('fullName', '---'),
                    font=("Segoe UI", 16, "bold"), text_color=self.text_primary).pack(side="left")
        
        code_badge = ctk.CTkFrame(header, fg_color=self.bg_light, corner_radius=6)
        code_badge.pack(side="left", padx=10)
        ctk.CTkLabel(code_badge, text=data.get('employeeCode', '---'),
                    font=("Segoe UI", 11), text_color=self.text_secondary).pack(padx=10, pady=4)
        
        dept_badge = ctk.CTkFrame(header, fg_color=self.accent_purple, corner_radius=6)
        dept_badge.pack(side="left")
        ctk.CTkLabel(dept_badge, text=data.get('department', '---'),
                    font=("Segoe UI", 11, "bold"), text_color="white").pack(padx=10, pady=4)
        
        # Stats grid
        stats_frame = ctk.CTkFrame(card, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20, pady=(0, 14))
        
        stats = [
            ("Total", str(data.get('total_days', 0)), self.text_primary),
            ("On Time", str(data.get('on_time_days', 0)), self.accent_green),
            ("Late", str(data.get('late_days', 0)), self.accent_orange),
            ("Absent", str(data.get('absent_days', 0)), self.accent_red),
        ]
        
        for label, value, color in stats:
            stat_box = ctk.CTkFrame(stats_frame, fg_color=self.bg_light, corner_radius=6)
            stat_box.pack(side="left", padx=4, expand=True, fill="x")
            ctk.CTkLabel(stat_box, text=label, font=("Segoe UI", 10), 
                        text_color=self.text_muted).pack(pady=(8, 2))
            ctk.CTkLabel(stat_box, text=value, font=("Segoe UI", 18, "bold"),
                        text_color=color).pack(pady=(0, 8))
    
    def format_time(self, t):
        if not t: return "--:--"
        try:
            if 'T' in t: return t.split('T')[1][:5]
            return t[:5]
        except: return t


def show_admin_attendance_summary_dialog(parent, api_client, colors):
    AdminAttendanceSummaryDialog(parent, api_client, colors)
