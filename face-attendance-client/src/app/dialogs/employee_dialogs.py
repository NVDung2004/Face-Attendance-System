"""Employee dialogs - Modern Clean UI"""

import tkinter as tk
from tkinter import messagebox
from datetime import date
from .base_dialog import BaseDialog

class EmployeeDialogs:
    """Employee dialogs with modern clean UI"""

    def __init__(self, main_app):
        self.main_app = main_app
        self.colors = main_app.colors
        
        self.bg_dark = "#1c2128"
        self.bg_card = "#2d333b"
        self.text_primary = "#f0f6fc"
        self.text_secondary = "#8b949e"
        self.border_color = "#30363d"
        self.accent_blue = "#58a6ff"
        self.accent_green = "#238636"

    def request_leave(self):
        if not self.main_app.employee_logged_in and not self.main_app.api_client.access_token:
            messagebox.showwarning("Not Logged In", "Employee login required!")
            return

        dialog = BaseDialog(
            self.main_app.root,
            "Request Leave",
            "500x450",
            self.accent_blue,
            self.colors
        )

        tk.Label(dialog.content, text="Leave Type", font=("Segoe UI", 11, "bold"),
                bg=self.bg_dark, fg=self.text_secondary).pack(anchor=tk.W, pady=(0, 10))

        leave_type_var = tk.StringVar(value="FULL_DAY")
        leave_frame = tk.Frame(dialog.content, bg=self.bg_dark)
        leave_frame.pack(fill=tk.X, pady=(0, 20))

        for text, value in [("Half Day", "HALF_DAY"), ("Full Day", "FULL_DAY"), ("Late Arrival", "LATE_ARRIVAL")]:
            tk.Radiobutton(leave_frame, text=text, variable=leave_type_var,
                          value=value, bg=self.bg_dark, fg=self.text_primary,
                          selectcolor=self.bg_card,
                          activebackground=self.bg_dark,
                          font=("Segoe UI", 11)).pack(side=tk.LEFT, padx=(0, 20))

        date_entry = dialog.create_input_field(dialog.content, "Date (YYYY-MM-DD)", default_value=str(date.today()))
        reason_entry = dialog.create_input_field(dialog.content, "Reason")

        def do_request():
            leave_type = leave_type_var.get()
            leave_date = date_entry.get()
            reason = reason_entry.get()

            if not reason:
                dialog.show_warning("Please provide a reason!")
                return

            result = self.main_app.api_client.request_leave(leave_date, leave_type, reason)

            if result:
                dialog.show_info("Leave request submitted")
                dialog.close()
            else:
                dialog.show_error("Failed to submit")

        date_entry.bind('<Return>', lambda e: reason_entry.focus())
        reason_entry.bind('<Return>', lambda e: do_request())
        dialog.bind('<Escape>', lambda e: dialog.close())

        dialog.create_buttons("Submit Request", do_request, self.accent_green)

    def show_create_ot_dialog(self):
        self.main_app.show_create_ot_dialog()

    def show_my_ot_requests(self):
        self.main_app.show_my_ot_requests()

    def show_my_leaves_dialog(self):
        if not self.main_app.employee_logged_in and not self.main_app.api_client.access_token:
            messagebox.showwarning("Not Logged In", "Please login first")
            return

        dialog = tk.Toplevel(self.main_app.root)
        dialog.title("My Leave Requests")
        dialog.geometry("700x540")
        dialog.configure(bg=self.bg_dark)
        dialog.grab_set()
        dialog.focus_force()
        
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() - 700) // 2
        y = (dialog.winfo_screenheight() - 540) // 2
        dialog.geometry(f"+{x}+{y}")

        tk.Frame(dialog, bg=self.accent_blue, height=3).pack(fill=tk.X)

        header_frame = tk.Frame(dialog, bg=self.bg_card, height=55)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        
        title = tk.Label(header_frame, text="MY LEAVE REQUESTS", font=("Segoe UI", 15, "bold"),
                        bg=self.bg_card, fg=self.text_primary)
        title.pack(side=tk.LEFT, padx=25, pady=15)

        text_frame = tk.Frame(dialog, bg=self.bg_card, relief=tk.FLAT, bd=0)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        text_widget = tk.Text(text_frame, font=("Consolas", 11), bg=self.bg_card, fg=self.text_primary,
                            padx=18, pady=18, wrap=tk.WORD, relief=tk.FLAT)
        text_widget.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)

        self._load_my_leaves_to_text(text_widget)

        close_btn = tk.Button(dialog, text="Close", command=dialog.destroy,
                            bg=self.bg_card, fg=self.text_primary, font=("Segoe UI", 12),
                            padx=30, pady=10, cursor="hand2", relief=tk.FLAT, bd=0,
                            activebackground=self.accent_blue, activeforeground="#ffffff")
        close_btn.pack(pady=(0, 18))
        
        dialog.bind('<Escape>', lambda e: dialog.destroy())

    def _load_my_leaves_to_text(self, text_widget):
        text_widget.delete("1.0", tk.END)
        text_widget.insert("1.0", "Loading...\n")
        text_widget.update()

        leaves = self.main_app.api_client.get_my_leaves()

        text_widget.delete("1.0", tk.END)

        if not leaves:
            text_widget.insert("1.0", "\n\n     No leave requests found.\n", "center")
            text_widget.tag_config("center", justify="center", font=("Segoe UI", 13))
            return

        header = "-" * 55 + "\n"
        header += "  LEAVE REQUESTS LIST\n"
        header += "-" * 55 + "\n\n"
        text_widget.insert("1.0", header)

        for i, leave in enumerate(leaves, 1):
            status = leave.get('status', 'UNKNOWN')
            status_text = {"APPROVED": "Approved", "REJECTED": "Rejected", "PENDING": "Pending"}.get(status, "Unknown")

            line = f"  #{i}  ID: {leave.get('id')}\n"
            line += f"      Date: {leave.get('leaveDate')}\n"
            line += f"      Type: {leave.get('leaveType')}\n"
            line += f"      Status: {status_text}\n"
            line += f"      Reason: {leave.get('reason')}\n"
            line += "  " + "-" * 45 + "\n\n"

            text_widget.insert("end", line)

    def employee_change_password(self):
        """ FIXED COMPLETE: UI giống Admin + NÚT ACCEPT"""
        if not self.main_app.employee_logged_in:
            messagebox.showwarning("Login Required", "Please login first")
            return

        import customtkinter as ctk
        
        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Change My Password")
        dialog.geometry("440x520")  #  Tăng thêm để chứa nút
        dialog.configure(fg_color=self.bg_dark)
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        
        # Center window
        dialog.update_idletasks()
        try:
            x = (dialog.winfo_screenwidth() - 440) // 2
            y = (dialog.winfo_screenheight() - 520) // 2
            dialog.geometry(f"+{x}+{y}")
        except:
            pass
        
        # Top accent line
        ctk.CTkFrame(dialog, fg_color=self.accent_blue, height=3, corner_radius=0).pack(fill="x")
        
        # Header
        header = ctk.CTkFrame(dialog, fg_color=self.bg_card, height=55, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="CHANGE MY PASSWORD", 
                    font=("Segoe UI", 15, "bold"), 
                    text_color=self.text_primary).pack(side="left", padx=25, pady=15)
        
        # Employee Info Card
        info_card = ctk.CTkFrame(dialog, fg_color=self.bg_card, corner_radius=8)
        info_card.pack(fill="x", padx=30, pady=(20, 0))
        
        info_inner = ctk.CTkFrame(info_card, fg_color=self.bg_card)
        info_inner.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(info_inner, text="LOGGED IN AS", 
                    font=("Segoe UI", 9, "bold"),
                    text_color=self.text_secondary).pack(anchor="w")
        
        emp_code = getattr(self.main_app.api_client, 'employee_code', 'N/A')
        emp_name = getattr(self.main_app.api_client, 'full_name', 'Unknown')
        
        ctk.CTkLabel(info_inner, 
                    text=f"{emp_code} - {emp_name}", 
                    font=("Segoe UI", 12, "bold"),
                    text_color=self.text_primary).pack(anchor="w", pady=(3, 0))
        
        # Input frame
        frame = ctk.CTkFrame(dialog, fg_color="transparent")
        frame.pack(fill="x", padx=40, pady=(20, 10))
        
        # Current Password
        ctk.CTkLabel(frame, text="Current Password", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        old_pwd_entry = ctk.CTkEntry(frame, height=44, show="*", 
                                    fg_color="#22272e",
                                    text_color=self.text_primary, 
                                    border_color=self.border_color, border_width=1,
                                    corner_radius=8, font=("Segoe UI", 13))
        old_pwd_entry.pack(fill="x", pady=(5, 15))
        old_pwd_entry.focus()
        
        # New Password
        ctk.CTkLabel(frame, text="New Password", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        new_pwd_entry = ctk.CTkEntry(frame, height=44, show="*", 
                                    fg_color="#22272e",
                                    text_color=self.text_primary, 
                                    border_color=self.border_color, border_width=1,
                                    corner_radius=8, font=("Segoe UI", 13))
        new_pwd_entry.pack(fill="x", pady=(5, 15))
        
        # Confirm Password
        ctk.CTkLabel(frame, text="Confirm New Password", text_color=self.text_secondary, 
                    font=("Segoe UI", 11, "bold")).pack(anchor="w")
        confirm_pwd_entry = ctk.CTkEntry(frame, height=44, show="*", 
                                        fg_color="#22272e",
                                        text_color=self.text_primary, 
                                        border_color=self.border_color, border_width=1,
                                        corner_radius=8, font=("Segoe UI", 13))
        confirm_pwd_entry.pack(fill="x", pady=(5, 0))  #  Không có padding bottom
        
        # Enter key navigation
        old_pwd_entry.bind('<Return>', lambda e: new_pwd_entry.focus())
        new_pwd_entry.bind('<Return>', lambda e: confirm_pwd_entry.focus())
        
        def do_change():
            old_pwd = old_pwd_entry.get().strip()
            new_pwd = new_pwd_entry.get().strip()
            confirm_pwd = confirm_pwd_entry.get().strip()

            if not old_pwd or not new_pwd:
                messagebox.showerror("Missing Info", "Please fill all fields", parent=dialog)
                return

            if len(new_pwd) < 6:
                messagebox.showerror("Invalid", "Password must be at least 6 characters", parent=dialog)
                return

            if new_pwd != confirm_pwd:
                messagebox.showerror("Mismatch", "Passwords do not match", parent=dialog)
                return

            if old_pwd == new_pwd:
                messagebox.showerror("Invalid", "New password must be different", parent=dialog)
                return

            emp_code = getattr(self.main_app.api_client, 'employee_code', '')
            if self.main_app.api_client.change_password(emp_code, old_pwd, new_pwd):
                messagebox.showinfo("Success", "Password changed successfully", parent=self.main_app.root)
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed - check current password", parent=dialog)
        
        confirm_pwd_entry.bind('<Return>', lambda e: do_change())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
        
        #  BIG BUTTON - ĐÂY NÀY!!!
        ctk.CTkButton(dialog, text="  CHANGE MY PASSWORD", height=56,
                    fg_color=self.accent_green, hover_color="#2ea043",
                    text_color="#ffffff", font=("Segoe UI", 14, "bold"),
                    corner_radius=10, command=do_change).pack(fill="x", padx=40, pady=(20, 20))
        #  pady=(20, 20) để có space phía trên và dưới nút