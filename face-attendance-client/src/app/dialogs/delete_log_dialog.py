"""Delete Log Dialog - Modern Clean UI"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import date
from .modern_datepicker import ModernDatePicker

class DeleteLogDialog:
    def __init__(self, parent, api_client, colors):
        self.api = api_client
        self.colors = colors
        
        self.win = ctk.CTkToplevel(parent)
        self.win.title("Delete Attendance Log")
        self.win.geometry("480x450")
        self.win.resizable(False, False)
        self.win.transient(parent)
        self.win.grab_set()
        
        self.bg_color = "#1a1f2e"
        self.card_color = "#2a3142"
        self.input_bg = "#252b3b"
        self.text_primary = "#f1f5f9"
        self.text_secondary = "#94a3b8"
        self.border_color = "#3b4559"
        self.accent_red = "#f87171"
        self.accent_orange = "#fbbf24"
        
        self.win.configure(fg_color=self.bg_color)
        
        self.win.update_idletasks()
        try:
            x = (self.win.winfo_screenwidth() // 2) - (self.win.winfo_width() // 2)
            y = (self.win.winfo_screenheight() // 2) - (self.win.winfo_height() // 2)
            self.win.geometry(f"+{x}+{y}")
        except:
            pass

        self.setup_ui()

    def setup_ui(self):
        header = ctk.CTkFrame(self.win, fg_color=self.card_color, height=55, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="DELETE ATTENDANCE LOG", 
                    font=("Segoe UI", 15, "bold"), 
                    text_color=self.text_primary).pack(side="left", padx=25, pady=15)
        
        # Accent line (red for danger)
        ctk.CTkFrame(self.win, height=3, fg_color=self.accent_red).pack(fill="x")

        # Form
        form_frame = ctk.CTkFrame(self.win, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=40, pady=25)

        # Employee ID
        ctk.CTkLabel(form_frame, text="Employee ID", font=("Segoe UI", 11), 
                    text_color=self.text_secondary).pack(anchor="w", pady=(0, 5))
        
        self.entry_code = ctk.CTkEntry(form_frame, placeholder_text="Ex: EMP001", 
                                      height=42, border_color=self.border_color,
                                      fg_color=self.input_bg, text_color=self.text_primary,
                                      corner_radius=8, border_width=1)
        self.entry_code.pack(fill="x", pady=(0, 18))

        # Date Input (Editable + Calendar Button)
        ctk.CTkLabel(form_frame, text="Select Date (YYYY-MM-DD)", font=("Segoe UI", 11), 
                    text_color=self.text_secondary).pack(anchor="w", pady=(0, 5))
        
        date_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        date_frame.pack(fill="x", pady=(0, 20))
        
        self.entry_date = ctk.CTkEntry(date_frame, placeholder_text="YYYY-MM-DD", 
                                      height=42, border_color=self.border_color,
                                      fg_color=self.input_bg, text_color=self.text_primary,
                                      corner_radius=8, border_width=1)
        self.entry_date.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_date.insert(0, str(date.today()))
        
        btn_calendar = ctk.CTkButton(date_frame, text="Cal", width=50, height=42,
                                    fg_color=self.card_color,
                                    hover_color="#3a4359",
                                    corner_radius=8,
                                    command=self.open_calendar)
        btn_calendar.pack(side="right")

        # Warning
        warning_frame = ctk.CTkFrame(form_frame, fg_color="#2e2a1a", corner_radius=8)
        warning_frame.pack(fill="x", pady=(10, 0))
        
        ctk.CTkLabel(warning_frame, text="Warning: This action cannot be undone.",
                    text_color=self.accent_orange, font=("Segoe UI", 11)).pack(pady=12)

        # Buttons
        btn_frame = ctk.CTkFrame(self.win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=40, pady=25, side="bottom")

        btn_cancel = ctk.CTkButton(btn_frame, text="Cancel", fg_color=self.card_color, 
                                  hover_color="#3a4359", text_color=self.text_secondary,
                                  height=42, corner_radius=8, command=self.win.destroy)
        btn_cancel.pack(side="left", fill="x", expand=True, padx=(0, 10))

        btn_delete = ctk.CTkButton(btn_frame, text="Delete Permanently", 
                                  fg_color=self.accent_red, 
                                  hover_color="#ef4444",
                                  text_color="#ffffff",
                                  font=("Segoe UI", 12, "bold"),
                                  height=42, corner_radius=8, command=self.delete)
        btn_delete.pack(side="right", fill="x", expand=True, padx=(10, 0))

    def open_calendar(self):
        def on_date_selected(selected_date_str):
            self.entry_date.delete(0, "end")
            self.entry_date.insert(0, selected_date_str)
            
        ModernDatePicker(self.win, on_date_selected, colors=self.colors)

    def delete(self):
        emp_code = self.entry_code.get().strip()
        target_date = self.entry_date.get().strip()

        if not emp_code:
            messagebox.showwarning("Missing Info", "Please enter Employee ID!")
            return
            
        import re
        if not re.match(r'\d{4}-\d{2}-\d{2}', target_date):
             messagebox.showerror("Invalid Date", "Format must be YYYY-MM-DD")
             return

        if messagebox.askyesno("Confirm Delete", 
                             f"Delete log for {emp_code} on {target_date}?\nData will be lost forever!"):
            try:
                ok = self.api.delete_attendance_log(emp_code, target_date)
                if ok:
                    messagebox.showinfo("Success", "Log deleted successfully!")
                    self.win.destroy()
                else:
                    messagebox.showerror("Error", "Failed to delete log.")
            except Exception as e:
                messagebox.showerror("Error", f"Error: {e}")
