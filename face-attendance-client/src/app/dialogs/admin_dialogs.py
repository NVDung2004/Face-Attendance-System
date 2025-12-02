"""Admin dialog handlers."""

import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime


class AdminDialogs:
    """Handles all admin-related dialogs"""
    
    def __init__(self, main_app):
        self.main_app = main_app
        self.api = main_app.api_client
        self.colors = main_app.colors
    
    def check_admin_login(self):
        """Check if admin is logged in"""
        if not self.main_app.admin_logged_in:
            messagebox.showwarning("Access Denied", "Admin login required!")
            return False
        return True
    
    # ===================================================================
    # 1. SET SHIFT TIME
    # ===================================================================
    def set_shift_time(self):
        """Admin: Set shift time dialog"""
        if not self.check_admin_login():
            return
        
        dialog = tk.Toplevel(self.main_app.root)
        dialog.title("Set Shift Time")
        dialog.geometry("400x300")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['accent_cyan'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="⏰ Set Shift Time",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['accent_cyan'],
            fg="white"
        ).pack(pady=15)
        
        # Form
        form = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        tk.Label(
            form,
            text="Start Time (HH:MM):",
            font=("Segoe UI", 11),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_primary']
        ).pack(anchor="w", pady=(10, 5))
        
        start_entry = tk.Entry(form, font=("Segoe UI", 12))
        start_entry.pack(fill=tk.X, pady=(0, 15))
        start_entry.insert(0, "08:00")
        
        tk.Label(
            form,
            text="End Time (HH:MM):",
            font=("Segoe UI", 11),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_primary']
        ).pack(anchor="w", pady=(10, 5))
        
        end_entry = tk.Entry(form, font=("Segoe UI", 12))
        end_entry.pack(fill=tk.X, pady=(0, 15))
        end_entry.insert(0, "17:00")
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        btn_frame.pack(fill=tk.X, padx=30, pady=(0, 20))
        
        def submit():
            start = start_entry.get().strip()
            end = end_entry.get().strip()
            
            if not start or not end:
                messagebox.showerror("Error", "All fields are required!")
                return
            
            if self.api.set_shift_time(start, end):
                messagebox.showinfo("Success", f"Shift time updated: {start} - {end}")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to set shift time!")
        
        tk.Button(
            btn_frame,
            text="Set Shift Time",
            command=submit,
            bg=self.colors['accent_cyan'],
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            bg=self.colors['bg_card_light'],
            fg=self.colors['text_primary'],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
    
    # ===================================================================
    # 2. REGISTER NEW USER
    # ===================================================================
    def register_new_user(self):
        """Admin: Register new user dialog WITH DROPDOWNS"""
        if not self.check_admin_login():
            return
        
        dialog = tk.Toplevel(self.main_app.root)
        dialog.title("Register New User")
        dialog.geometry("550x800")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['accent_green'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="➕ Register New User",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['accent_green'],
            fg="white"
        ).pack(pady=15)
        
        # Form
        form_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Scrollable
        canvas = tk.Canvas(form_frame, bg=self.colors['bg_dark'], highlightthickness=0)
        scrollbar = tk.Scrollbar(form_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_dark'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Load data from API
        print("📥 Loading departments and positions...")
        departments = self.api.get_all_departments()
        positions = self.api.get_all_positions()
        
        dept_names = [d.get('name', 'Unknown') for d in departments] if departments else ["IT", "HR", "Sales", "Finance"]
        position_names = [p.get('name', 'Unknown') for p in positions] if positions else ["Developer", "Manager", "Intern", "Senior"]
        level_names = ["Intern", "Junior", "Mid-Level", "Senior", "Lead", "Manager"]
        
        print(f"✓ Loaded {len(dept_names)} departments, {len(position_names)} positions")
        
        entries = {}
        row = 0
        
        # Full Name
        tk.Label(scrollable_frame, text="Full Name *:", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_primary'], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 10))
        full_name_entry = tk.Entry(scrollable_frame, font=("Segoe UI", 11))
        full_name_entry.grid(row=row, column=1, sticky="ew", pady=10)
        entries['fullName'] = full_name_entry
        row += 1
        
        # Email
        tk.Label(scrollable_frame, text="Email *:", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_primary'], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 10))
        email_entry = tk.Entry(scrollable_frame, font=("Segoe UI", 11))
        email_entry.grid(row=row, column=1, sticky="ew", pady=10)
        entries['email'] = email_entry
        row += 1
        
        # Phone
        tk.Label(scrollable_frame, text="Phone Number *:", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_primary'], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 10))
        phone_entry = tk.Entry(scrollable_frame, font=("Segoe UI", 11))
        phone_entry.grid(row=row, column=1, sticky="ew", pady=10)
        entries['phoneNumber'] = phone_entry
        row += 1
        
        # Password
        tk.Label(scrollable_frame, text="Password *:", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_primary'], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 10))
        password_entry = tk.Entry(scrollable_frame, show="*", font=("Segoe UI", 11))
        password_entry.grid(row=row, column=1, sticky="ew", pady=10)
        entries['password'] = password_entry
        row += 1
        
        # Department - DROPDOWN
        tk.Label(scrollable_frame, text="Department *:", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_primary'], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 10))
        dept_var = tk.StringVar(value=dept_names[0] if dept_names else "IT")
        dept_combo = ttk.Combobox(scrollable_frame, textvariable=dept_var, values=dept_names, 
                                font=("Segoe UI", 11), state="readonly")
        dept_combo.grid(row=row, column=1, sticky="ew", pady=10)
        entries['departmentName'] = dept_var
        row += 1
        
        # Position - DROPDOWN
        tk.Label(scrollable_frame, text="Position *:", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_primary'], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 10))
        pos_var = tk.StringVar(value=position_names[0] if position_names else "Developer")
        pos_combo = ttk.Combobox(scrollable_frame, textvariable=pos_var, values=position_names,
                                font=("Segoe UI", 11), state="readonly")
        pos_combo.grid(row=row, column=1, sticky="ew", pady=10)
        entries['positionName'] = pos_var
        row += 1
        
        # Level - DROPDOWN
        tk.Label(scrollable_frame, text="Level *:", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_primary'], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 10))
        level_var = tk.StringVar(value="Junior")
        level_combo = ttk.Combobox(scrollable_frame, textvariable=level_var, values=level_names,
                                font=("Segoe UI", 11), state="readonly")
        level_combo.grid(row=row, column=1, sticky="ew", pady=10)
        entries['levelName'] = level_var
        row += 1
        
        # Negotiated Salary
        tk.Label(scrollable_frame, text="Negotiated Salary:", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_secondary'], anchor="w"
        ).grid(row=row, column=0, sticky="w", pady=10, padx=(0, 10))
        salary_entry = tk.Entry(scrollable_frame, font=("Segoe UI", 11))
        salary_entry.insert(0, "Leave empty for auto calculation")
        salary_entry.config(fg='gray')
        salary_entry.grid(row=row, column=1, sticky="ew", pady=10)
        entries['negotiatedSalary'] = salary_entry
        
        def salary_focus_in(e):
            if salary_entry.get() == "Leave empty for auto calculation":
                salary_entry.delete(0, tk.END)
                salary_entry.config(fg='black')
        
        def salary_focus_out(e):
            if not salary_entry.get():
                salary_entry.insert(0, "Leave empty for auto calculation")
                salary_entry.config(fg='gray')
        
        salary_entry.bind("<FocusIn>", salary_focus_in)
        salary_entry.bind("<FocusOut>", salary_focus_out)
        
        scrollable_frame.columnconfigure(1, weight=1)
        
        # Tips
        tip_frame = tk.Frame(form_frame, bg=self.colors['bg_card'])
        tip_frame.pack(pady=10, fill=tk.X)
        tk.Label(tip_frame, text="💡 All dropdowns load from database", font=("Segoe UI", 9),
                bg=self.colors['bg_card'], fg=self.colors['accent_blue']
        ).pack(padx=10, pady=8)
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        button_frame.pack(fill=tk.X, padx=30, pady=(0, 20))
        
        def submit():
            salary_val = entries['negotiatedSalary'].get().strip()
            if salary_val == "Leave empty for auto calculation":
                salary_val = ""
            
            user_data = {
                "fullName": entries['fullName'].get().strip(),
                "email": entries['email'].get().strip(),
                "phoneNumber": entries['phoneNumber'].get().strip(),
                "password": entries['password'].get().strip(),
                "departmentName": entries['departmentName'].get(),
                "positionName": entries['positionName'].get(),
                "levelName": entries['levelName'].get(),
                "negotiatedSalary": salary_val
            }
            
            if not all([user_data['fullName'], user_data['email'], user_data['phoneNumber'], 
                    user_data['password'], user_data['departmentName'], user_data['positionName'], 
                    user_data['levelName']]):
                messagebox.showerror("Error", "All fields marked with * are required!")
                return
            
            result = self.api.admin_register_user(user_data)
            if result:
                messagebox.showinfo("Success", f"User created!\nEmployee Code: {result.get('employeeCode')}")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to create user!")
        
        tk.Button(button_frame, text="Register User", command=submit,
                bg=self.colors['accent_green'], fg="white", font=("Segoe UI", 11, "bold"),
                relief=tk.FLAT, cursor="hand2", padx=20, pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                bg=self.colors['bg_card_light'], fg=self.colors['text_primary'],
                font=("Segoe UI", 11), relief=tk.FLAT, cursor="hand2", padx=20, pady=10
        ).pack(side=tk.LEFT, padx=5)
        
    # ===================================================================
    # 3. RESET ALL TODAY
    # ===================================================================
    def reset_all(self):
        """Admin: Reset all attendance for today"""
        if not self.check_admin_login():
            return
        
        if messagebox.askyesno(
            "RESET ALL TODAY",
            "Are you sure you want to DELETE ALL attendance records for today?\n\nThis action CANNOT be undone!",
            icon='warning'
        ):
            if self.api.reset_all_today():
                messagebox.showinfo("Success", "All attendance records for today have been reset!")
            else:
                messagebox.showerror("Error", "Failed to reset attendance!")
    
    # ===================================================================
    # 4. ADMIN CHANGE PASSWORD
    # ===================================================================
    def admin_change_password(self):
        """Admin: Change own password"""
        if not self.check_admin_login():
            return
        
        dialog = tk.Toplevel(self.main_app.root)
        dialog.title("Change Admin Password")
        dialog.geometry("400x350")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['accent_blue'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="🔐 Change Password",
            font=("Segoe UI", 16, "bold"),
            bg=self.colors['accent_blue'],
            fg="white"
        ).pack(pady=15)
        
        # Form
        form = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Old password
        tk.Label(
            form,
            text="Current Password:",
            font=("Segoe UI", 11),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_primary']
        ).pack(anchor="w", pady=(10, 5))
        
        old_pass = tk.Entry(form, show="*", font=("Segoe UI", 12))
        old_pass.pack(fill=tk.X, pady=(0, 15))
        
        # New password
        tk.Label(
            form,
            text="New Password:",
            font=("Segoe UI", 11),
            bg=self.colors['bg_dark'],
            fg=self.colors['text_primary']
        ).pack(anchor="w", pady=(10, 5))
        
        new_pass = tk.Entry(form, show="*", font=("Segoe UI", 12))
        new_pass.pack(fill=tk.X, pady=(0, 15))
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        btn_frame.pack(fill=tk.X, padx=30, pady=(0, 20))
        
        def submit():
            old = old_pass.get().strip()
            new = new_pass.get().strip()
            
            if not old or not new:
                messagebox.showerror("Error", "All fields are required!")
                return
            
            emp_code = self.api.employee_code
            if self.api.employee_change_password(emp_code, old, new):
                messagebox.showinfo("Success", "Password changed successfully!")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to change password!")
        
        tk.Button(
            btn_frame,
            text="Change Password",
            command=submit,
            bg=self.colors['accent_blue'],
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            bg=self.colors['bg_card_light'],
            fg=self.colors['text_primary'],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            cursor="hand2",
            padx=20,
            pady=10
        ).pack(side=tk.LEFT, padx=5)