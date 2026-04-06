"""Admin dialog handlers - Modern Clean UI"""

import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime

class AdminDialogs:
    """Admin dialogs with modern clean UI"""
    
    def __init__(self, main_app):
        self.main_app = main_app
        self.api = main_app.api_client
        self.colors = main_app.colors
        
        self.bg_color = "#1c2128"
        self.card_color = "#2d333b"
        self.input_bg = "#22272e"
        self.text_primary = "#f0f6fc"
        self.text_secondary = "#8b949e"
        self.border_color = "#30363d"
        self.accent_blue = "#58a6ff"
        self.accent_green = "#238636"
        
        self.dropdown_fg = "#2d333b"
        self.dropdown_hover = "#373e47"
        self.dropdown_text = "#f0f6fc"
    
    def check_admin_login(self):
        if not self.main_app.admin_logged_in:
            messagebox.showwarning("Access Denied", "Admin login required!")
            return False
        return True
    
    # ===================================================================
    # 1. SET SHIFT TIME
    # ===================================================================
    
    def set_shift_time(self):
        if not self.check_admin_login(): return
        
        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Set Shift Schedule")
        dialog.geometry("460x400")
        dialog.configure(fg_color=self.bg_color)
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        self._center_window(dialog)
        
        ctk.CTkFrame(dialog, fg_color=self.accent_blue, height=3, corner_radius=0).pack(fill="x")
        
        header = ctk.CTkFrame(dialog, fg_color=self.card_color, height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="SHIFT SCHEDULE", 
                    font=("Segoe UI", 16, "bold"), 
                    text_color=self.text_primary).pack(side="left", padx=25, pady=18)
        
        ctk.CTkLabel(dialog, text="Configure working hours (HH:MM)", 
                    font=("Segoe UI", 12), text_color=self.text_secondary).pack(pady=(25, 20))
        
        frame = ctk.CTkFrame(dialog, fg_color="transparent")
        frame.pack(fill="x", padx=50)
        
        times = [f"{h:02d}:{m:02d}" for h in range(6, 22) for m in (0, 30)]
        
        ctk.CTkLabel(frame, text="Start Time", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        
        start_combo = ctk.CTkComboBox(frame, values=times, height=44,
                                     fg_color=self.input_bg, text_color=self.text_primary,
                                     border_color=self.border_color, border_width=1,
                                     dropdown_fg_color=self.dropdown_fg, 
                                     dropdown_text_color=self.dropdown_text,
                                     dropdown_hover_color=self.dropdown_hover,
                                     button_color=self.accent_blue,
                                     corner_radius=8, font=("Segoe UI", 13))
        start_combo.set("08:00")
        start_combo.pack(fill="x", pady=(5, 18))
        
        ctk.CTkLabel(frame, text="End Time", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        
        end_combo = ctk.CTkComboBox(frame, values=times, height=44,
                                   fg_color=self.input_bg, text_color=self.text_primary,
                                   border_color=self.border_color, border_width=1,
                                   dropdown_fg_color=self.dropdown_fg,
                                   dropdown_text_color=self.dropdown_text,
                                   dropdown_hover_color=self.dropdown_hover,
                                   button_color=self.accent_blue,
                                   corner_radius=8, font=("Segoe UI", 13))
        end_combo.set("17:00")
        end_combo.pack(fill="x", pady=(5, 25))
        
        def submit():
            start = start_combo.get().strip()
            end = end_combo.get().strip()
            
            import re
            if not re.match(r'^\d{1,2}:\d{2}$', start) or not re.match(r'^\d{1,2}:\d{2}$', end):
                messagebox.showerror("Invalid Format", "Please enter time as HH:MM")
                return

            if self.api.set_shift_time(start, end):
                messagebox.showinfo("Success", f"Shift updated: {start} - {end}")
                if hasattr(self.main_app, 'header'):
                    self.main_app.header.update_shift_time_display(start, end, None, "Admin")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to update shift time")

        dialog.bind('<Return>', lambda e: submit())
        dialog.bind('<Escape>', lambda e: dialog.destroy())

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=50, pady=20)
        
        ctk.CTkButton(btn_frame, text="Cancel", width=130, height=44,
                     fg_color=self.card_color, 
                     hover_color=self.dropdown_hover, text_color=self.text_secondary,
                     corner_radius=8, font=("Segoe UI", 12),
                     command=dialog.destroy).pack(side="left")
                     
        ctk.CTkButton(btn_frame, text="Save Changes", width=170, height=44,
                     fg_color=self.accent_green, hover_color="#2ea043",
                     text_color="#ffffff", font=("Segoe UI", 12, "bold"),
                     corner_radius=8, command=submit).pack(side="right")

    # ===================================================================
    # 2. REGISTER NEW USER
    # ===================================================================
    
    def register_new_user(self):
        if not self.check_admin_login(): return
        
        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Register New Employee")
        dialog.geometry("780x580")
        dialog.configure(fg_color=self.bg_color)
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        self._center_window(dialog)
        
        ctk.CTkFrame(dialog, fg_color=self.accent_blue, height=3, corner_radius=0).pack(fill="x")
        
        header = ctk.CTkFrame(dialog, fg_color=self.card_color, height=60, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="NEW EMPLOYEE REGISTRATION", 
                    font=("Segoe UI", 16, "bold"), 
                    text_color=self.text_primary).pack(side="left", padx=30, pady=18)
        
        scroll = ctk.CTkScrollableFrame(dialog, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=25, pady=15)
        
        entries = {}
        input_chain = []

        def add_input(parent, label, key, row, col, show=None):
            frame = ctk.CTkFrame(parent, fg_color="transparent")
            frame.grid(row=row, column=col, sticky="ew", padx=10, pady=10)
            
            ctk.CTkLabel(frame, text=label, font=("Segoe UI", 11, "bold"), 
                        text_color=self.text_secondary).pack(anchor="w", pady=(0, 6))
            
            entry = ctk.CTkEntry(frame, height=44, fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
            if show: entry.configure(show=show)
            entry.pack(fill="x")
            
            entries[key] = entry
            input_chain.append(entry)

        def add_combo(parent, label, key, values, row, col):
            frame = ctk.CTkFrame(parent, fg_color="transparent")
            frame.grid(row=row, column=col, sticky="ew", padx=10, pady=10)
            
            ctk.CTkLabel(frame, text=label, font=("Segoe UI", 11, "bold"), 
                        text_color=self.text_secondary).pack(anchor="w", pady=(0, 6))
            
            combo = ctk.CTkComboBox(frame, height=44, values=values,
                                   fg_color=self.input_bg, text_color=self.text_primary,
                                   border_color=self.border_color, border_width=1,
                                   dropdown_fg_color=self.dropdown_fg,
                                   dropdown_text_color=self.dropdown_text,
                                   dropdown_hover_color=self.dropdown_hover,
                                   button_color=self.accent_blue,
                                   corner_radius=8, font=("Segoe UI", 13))
            combo.pack(fill="x")
            entries[key] = combo

        try:
            depts = [d.get('name') for d in self.api.get_all_departments() if d.get('name')] or ["IT", "HR", "Sales"]
            positions = [p.get('name') for p in self.api.get_all_positions() if p.get('name')] or ["Staff", "Manager"]
        except:
            depts, positions = ["IT", "HR"], ["Staff"]
            
        levels = ["Intern", "Junior", "Mid-Level", "Senior", "Lead", "Manager"]

        scroll.grid_columnconfigure(0, weight=1)
        scroll.grid_columnconfigure(1, weight=1)

        section1 = ctk.CTkLabel(scroll, text="Personal Information", 
                               font=("Segoe UI", 13, "bold"), text_color=self.accent_blue)
        section1.grid(row=0, column=0, columnspan=2, sticky="w", padx=10, pady=(5, 0))
        
        add_input(scroll, "Full Name *", "fullName", 1, 0)
        add_input(scroll, "Email Address *", "email", 1, 1)
        add_input(scroll, "Phone Number *", "phoneNumber", 2, 0)
        add_input(scroll, "Password *", "password", 2, 1, show="*")
        
        section2 = ctk.CTkLabel(scroll, text="Job Details", 
                               font=("Segoe UI", 13, "bold"), text_color=self.accent_blue)
        section2.grid(row=3, column=0, columnspan=2, sticky="w", padx=10, pady=(20, 0))
        
        add_combo(scroll, "Department *", "departmentName", depts, 4, 0)
        add_combo(scroll, "Position *", "positionName", positions, 4, 1)
        add_combo(scroll, "Level", "levelName", levels, 5, 0)

        for i in range(len(input_chain) - 1):
            input_chain[i].bind('<Return>', lambda e, next_w=input_chain[i+1]: next_w.focus())

        def submit():
            data = {k: v.get().strip() for k, v in entries.items()}
            
            required = ['fullName', 'email', 'phoneNumber', 'password', 'departmentName', 'positionName']
            if any(not data[k] for k in required):
                messagebox.showerror("Missing Info", "Please fill in all required fields (*)")
                return
            
            res = self.api.admin_register_user(data)
            if res:
                code = res.get('employeeCode', 'N/A')
                messagebox.showinfo("Success", f"Employee Created\n\nID: {code}\nName: {data['fullName']}")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to create user")

        if input_chain:
            input_chain[-1].bind('<Return>', lambda e: submit())
        dialog.bind('<Escape>', lambda e: dialog.destroy())

        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=15)
        
        ctk.CTkButton(btn_frame, text="Cancel", height=44,
                     fg_color=self.card_color, 
                     hover_color=self.dropdown_hover, text_color=self.text_secondary,
                     corner_radius=8, font=("Segoe UI", 12),
                     command=dialog.destroy).pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        ctk.CTkButton(btn_frame, text="Create Employee", height=44,
                     fg_color=self.accent_green, hover_color="#2ea043",
                     text_color="#ffffff", font=("Segoe UI", 12, "bold"),
                     corner_radius=8, command=submit).pack(side="right", fill="x", expand=True, padx=(10, 0))

    # ===================================================================
    # 3. ADMIN CHANGE PASSWORD
    # ===================================================================
    
   # ===================================================================
# 3. ADMIN CHANGE PASSWORD - FIXED BUTTON
# ===================================================================

    def admin_change_password(self):
        if not self.check_admin_login(): return
        
        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Change Password")
        dialog.geometry("440x450")  #  Tăng chiều cao
        dialog.configure(fg_color=self.bg_color)
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        self._center_window(dialog)
        
        ctk.CTkFrame(dialog, fg_color=self.accent_blue, height=3, corner_radius=0).pack(fill="x")
        
        header = ctk.CTkFrame(dialog, fg_color=self.card_color, height=55, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="CHANGE PASSWORD", 
                    font=("Segoe UI", 15, "bold"), 
                    text_color=self.text_primary).pack(side="left", padx=25, pady=15)
        
        frame = ctk.CTkFrame(dialog, fg_color="transparent")
        frame.pack(fill="x", padx=40, pady=25)
        
        ctk.CTkLabel(frame, text="Employee ID", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        code_entry = ctk.CTkEntry(frame, height=44, fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
        code_entry.pack(fill="x", pady=(5, 15))
        code_entry.insert(0, getattr(self.api, 'employee_code', ''))
        code_entry.focus()
        
        ctk.CTkLabel(frame, text="Current Password", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        old_entry = ctk.CTkEntry(frame, height=44, show="*", fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
        old_entry.pack(fill="x", pady=(5, 15))
        
        ctk.CTkLabel(frame, text="New Password", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        new_entry = ctk.CTkEntry(frame, height=44, show="*", fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
        new_entry.pack(fill="x", pady=(5, 20))
        
        code_entry.bind('<Return>', lambda e: old_entry.focus())
        old_entry.bind('<Return>', lambda e: new_entry.focus())
        
        def submit():
            c, o, n = code_entry.get(), old_entry.get(), new_entry.get()
            if not all([c, o, n]):
                messagebox.showwarning("Missing", "Please fill all fields")
                return
            
            if self.api.admin_change_password(c, o, n):
                messagebox.showinfo("Success", "Password updated successfully")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to update password")

        new_entry.bind('<Return>', lambda e: submit())
        dialog.bind('<Escape>', lambda e: dialog.destroy())

        #  FIXED: Nút to hơn, chữ rõ hơn
        ctk.CTkButton(dialog, text="  UPDATE PASSWORD", height=52,  # ← Tăng từ 44 → 52
                    fg_color=self.accent_green, hover_color="#2ea043",
                    text_color="#ffffff", font=("Segoe UI", 13, "bold"),  # ← Tăng từ 12 → 13
                    corner_radius=10, command=submit).pack(fill="x", padx=40, pady=(10, 20))


    # ===================================================================
    # 4. ADMIN RESET EMPLOYEE PASSWORD - FIXED BUTTON
    # ===================================================================
    def admin_reset_employee_password(self):
        if not self.check_admin_login(): return
        
        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Reset Employee Password")
        dialog.geometry("440x370")  #  Tăng chiều cao
        dialog.configure(fg_color=self.bg_color)
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        self._center_window(dialog)
        
        ctk.CTkFrame(dialog, fg_color=self.accent_blue, height=3, corner_radius=0).pack(fill="x")
        
        header = ctk.CTkFrame(dialog, fg_color=self.card_color, height=55, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="RESET EMPLOYEE PASSWORD", 
                    font=("Segoe UI", 15, "bold"), 
                    text_color=self.text_primary).pack(side="left", padx=25, pady=15)
        
        frame = ctk.CTkFrame(dialog, fg_color="transparent")
        frame.pack(fill="x", padx=40, pady=25)
        
        ctk.CTkLabel(frame, text="Employee ID", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        code_entry = ctk.CTkEntry(frame, height=44, fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
        code_entry.pack(fill="x", pady=(5, 15))
        code_entry.focus()
        
        ctk.CTkLabel(frame, text="New Password", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        new_entry = ctk.CTkEntry(frame, height=44, show="*", fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
        new_entry.pack(fill="x", pady=(5, 25))
        
        code_entry.bind('<Return>', lambda e: new_entry.focus())
        
        def submit():
            c, n = code_entry.get().strip(), new_entry.get().strip()
            if not all([c, n]):
                messagebox.showwarning("Missing", "Please fill all fields")
                return
            result = self.api.reset_password(c, n)
            if result.get('success'):
                messagebox.showinfo("Success", f"Password reset for {c}")
                dialog.destroy()
            else:
                messagebox.showerror("Error", f"Failed: {result.get('error', 'Unknown error')}")
        
        new_entry.bind('<Return>', lambda e: submit())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
        
        #  FIXED: Nút to hơn nhiều, chữ in hoa, icon
        ctk.CTkButton(
            dialog, text="🔄  RESET PASSWORD", height=56,  # ← Tăng từ 44 → 56
            fg_color=self.accent_green, hover_color="#2ea043",
            text_color="#ffffff", font=("Segoe UI", 14, "bold"),  # ← Tăng từ 12 → 14
            corner_radius=10, command=submit
        ).pack(fill="x", padx=40, pady=(5, 20))


    # ===================================================================
    # 5. ADMIN CHANGE OWN PASSWORD - FIXED (XÓA NÚT TRÙNG)
    # ===================================================================
    def admin_change_own_password(self):
        if not self.check_admin_login(): return
        
        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Change My Password")
        dialog.geometry("440x450")  #  Tăng chiều cao
        dialog.configure(fg_color=self.bg_color)
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        self._center_window(dialog)
        
        ctk.CTkFrame(dialog, fg_color=self.accent_blue, height=3, corner_radius=0).pack(fill="x")
        
        header = ctk.CTkFrame(dialog, fg_color=self.card_color, height=55, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="CHANGE MY PASSWORD", 
                    font=("Segoe UI", 15, "bold"), 
                    text_color=self.text_primary).pack(side="left", padx=25, pady=15)
        
        frame = ctk.CTkFrame(dialog, fg_color="transparent")
        frame.pack(fill="x", padx=40, pady=25)
        
        ctk.CTkLabel(frame, text="Employee ID", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        code_entry = ctk.CTkEntry(frame, height=44, fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
        code_entry.pack(fill="x", pady=(5, 15))
        code_entry.insert(0, getattr(self.api, 'employee_code', ''))
        code_entry.focus()
        
        ctk.CTkLabel(frame, text="Current Password", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        old_entry = ctk.CTkEntry(frame, height=44, show="*", fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
        old_entry.pack(fill="x", pady=(5, 15))
        
        ctk.CTkLabel(frame, text="New Password", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        new_entry = ctk.CTkEntry(frame, height=44, show="*", fg_color=self.input_bg, 
                                text_color=self.text_primary, 
                                border_color=self.border_color, border_width=1,
                                corner_radius=8, font=("Segoe UI", 13))
        new_entry.pack(fill="x", pady=(5, 20))
        
        code_entry.bind('<Return>', lambda e: old_entry.focus())
        old_entry.bind('<Return>', lambda e: new_entry.focus())
        
        def submit():
            c, o, n = code_entry.get().strip(), old_entry.get().strip(), new_entry.get().strip()
            if not all([c, o, n]):
                messagebox.showwarning("Missing", "Please fill all fields")
                return
            
            if self.api.change_password(c, o, n):
                messagebox.showinfo("Success", "Password changed successfully")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to change password")
        
        new_entry.bind('<Return>', lambda e: submit())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
        
        #  FIXED: CHỈ 1 NÚT TO, ICON ĐẸP
        ctk.CTkButton(dialog, text="  CHANGE MY PASSWORD", height=56,  # ← Tăng height
                    fg_color=self.accent_green, hover_color="#2ea043",
                    text_color="#ffffff", font=("Segoe UI", 14, "bold"),  # ← Font lớn hơn
                    corner_radius=10, command=submit).pack(fill="x", padx=40, pady=(5, 20))

    def _center_window(self, win):
        win.update_idletasks()
        try:
            x = (win.winfo_screenwidth() - win.winfo_width()) // 2
            y = (win.winfo_screenheight() - win.winfo_height()) // 2
            win.geometry(f"+{x}+{y}")
        except:
            pass
