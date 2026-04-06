"""Modern Date Picker - Clean UI"""

import customtkinter as ctk
import calendar
from datetime import date
from typing import Optional, Callable, Dict, Any


class ModernDatePicker(ctk.CTkToplevel):
    def __init__(self, parent, callback: Callable[[str], None], current_date: Optional[date] = None, colors: Optional[Dict[str, Any]] = None):
        super().__init__(parent)
        self.callback = callback
        self.colors = colors or {}
        self.selected_date = current_date or date.today()
        self.current_month = self.selected_date.month
        self.current_year = self.selected_date.year
        
        # Window setup
        self.title("Select Date")
        self.geometry("340x360")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        
        self.bg_color = "#1a1f2e"
        self.card_color = "#2a3142"
        self.accent_color = "#4a9eff"
        self.text_primary = "#f1f5f9"
        self.text_secondary = "#94a3b8"
        
        self.configure(fg_color=self.bg_color)
        
        self.update_idletasks()
        try:
            x = parent.winfo_rootx() + 50
            y = parent.winfo_rooty() + 50
            self.geometry(f"+{x}+{y}")
        except:
            pass
        
        self.setup_ui()
        self.render_calendar()

    def setup_ui(self):
        # Header
        self.header = ctk.CTkFrame(self, fg_color=self.card_color, height=55, corner_radius=0)
        self.header.pack(fill="x")
        
        self.btn_prev = ctk.CTkButton(self.header, text="<", width=35, height=35,
                                     fg_color="transparent", hover_color=self.bg_color,
                                     text_color=self.text_primary, font=("Segoe UI", 15, "bold"),
                                     corner_radius=6, command=self.prev_month)
        self.btn_prev.pack(side="left", padx=12, pady=10)
        
        self.lbl_month = ctk.CTkLabel(self.header, text="Month Year", 
                                     font=("Segoe UI", 14, "bold"),
                                     text_color=self.accent_color) 
        self.lbl_month.pack(side="left", expand=True)
        
        self.btn_next = ctk.CTkButton(self.header, text=">", width=35, height=35,
                                     fg_color="transparent", hover_color=self.bg_color,
                                     text_color=self.text_primary, font=("Segoe UI", 15, "bold"),
                                     corner_radius=6, command=self.next_month)
        self.btn_next.pack(side="right", padx=12, pady=10)
        
        # Days Header
        self.days_header = ctk.CTkFrame(self, fg_color="transparent")
        self.days_header.pack(fill="x", padx=12, pady=(12, 0))
        
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] 
        for day in days:
            lbl = ctk.CTkLabel(self.days_header, text=day, width=40, 
                             text_color=self.text_secondary, font=("Segoe UI", 10))
            lbl.pack(side="left", expand=True)
            
        # Grid
        self.grid_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True, padx=12, pady=12)

    def render_calendar(self):
        month_name = calendar.month_name[self.current_month]
        self.lbl_month.configure(text=f"{month_name} {self.current_year}")
        
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
            
        cal = calendar.monthcalendar(self.current_year, self.current_month)
        
        row = 0
        for week in cal:
            col = 0
            for day in week:
                if day != 0:
                    is_today = (day == date.today().day and self.current_month == date.today().month and self.current_year == date.today().year)
                    is_selected = (day == self.selected_date.day and self.current_month == self.selected_date.month and self.current_year == self.selected_date.year)
                    
                    fg = self.accent_color if is_selected else "transparent"
                    txt = "#ffffff" if is_selected else (self.accent_color if is_today else self.text_primary)
                    
                    btn = ctk.CTkButton(self.grid_frame, text=str(day), width=38, height=38,
                                         fg_color=fg, text_color=txt,
                                         hover_color=self.card_color, corner_radius=8,
                                         font=("Segoe UI", 11),
                                         command=lambda d=day: self.on_date_click(d))
                    btn.grid(row=row, column=col, sticky="nsew", padx=2, pady=2)
                col += 1
            row += 1
            
        for i in range(7):
            self.grid_frame.grid_columnconfigure(i, weight=1)

    def prev_month(self):
        self.current_month -= 1
        if self.current_month == 0:
            self.current_month = 12
            self.current_year -= 1
        self.render_calendar()

    def next_month(self):
        self.current_month += 1
        if self.current_month == 13:
            self.current_month = 1
            self.current_year += 1
        self.render_calendar()

    def on_date_click(self, day):
        selected = date(self.current_year, self.current_month, day)
        self.callback(selected.strftime("%Y-%m-%d"))
        self.destroy()
