"""Employee functionality dialogs."""

import tkinter as tk
from tkinter import messagebox
from datetime import date
from .base_dialog import BaseDialog

class EmployeeDialogs:
    """Employee dialog handlers"""

    def __init__(self, main_app):
        self.main_app = main_app
        self.colors = main_app.colors

    def request_leave(self):
        """Request leave"""
        if not self.main_app.employee_logged_in and not self.main_app.api_client.access_token:
            messagebox.showwarning("Not Logged In", "Employee login required!")
            return

        dialog = BaseDialog(
            self.main_app.root,
            "📋 Request Leave",
            "500x450",
            self.colors['accent_orange'],
            self.colors
        )

        # Leave type
        tk.Label(dialog.content, text="Leave Type", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_secondary']).pack(anchor=tk.W, pady=(0, 5))

        leave_type_var = tk.StringVar(value="FULL_DAY")
        leave_frame = tk.Frame(dialog.content, bg=self.colors['bg_dark'])
        leave_frame.pack(fill=tk.X, pady=(0, 15))

        for text, value in [("Half Day", "HALF_DAY"), ("Full Day", "FULL_DAY"), ("Late Arrival", "LATE_ARRIVAL")]:
            tk.Radiobutton(leave_frame, text=text, variable=leave_type_var,
                          value=value, bg=self.colors['bg_dark'], fg=self.colors['text_primary'],
                          selectcolor=self.colors['bg_card'],
                          activebackground=self.colors['bg_dark'],
                          font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=(0, 20))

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
                dialog.show_info("✅ Leave request submitted!")
                dialog.close()
            else:
                dialog.show_error("❌ Failed to submit")

        dialog.create_buttons("Submit", do_request, self.colors['accent_orange'])

    # ====== BỔ SUNG CHỨC NĂNG OT ======

    def show_create_ot_dialog(self):
        """Employee: Mở dialog tạo yêu cầu OT"""
        self.main_app.show_create_ot_dialog()

    def show_my_ot_requests(self):
        self.main_app.show_my_ot_requests()

    def show_my_leaves_dialog(self):
        """Mở cửa sổ hiển thị danh sách nghỉ phép"""
        if not self.main_app.employee_logged_in and not self.main_app.api_client.access_token:
            messagebox.showwarning("Chưa đăng nhập", "Vui lòng đăng nhập nhân viên để xem đơn nghỉ phép!")
            return

        dialog = tk.Toplevel(self.main_app.root)
        dialog.title("My Leave Requests")
        dialog.geometry("700x600")
        dialog.configure(bg=self.colors['bg_card'])
        dialog.grab_set()
        dialog.focus_force()

        # Tiêu đề
        title = tk.Label(dialog, text="MY LEAVE REQUESTS", font=("Segoe UI", 14, "bold"),
                        bg=self.colors['bg_card'], fg=self.colors['accent_blue'])
        title.pack(pady=(15, 10))

        # Text widget
        text_frame = tk.Frame(dialog, bg="white", relief=tk.SUNKEN, bd=1)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        text_widget = tk.Text(text_frame, font=("Consolas", 10), bg="white", fg="#222",
                            padx=10, pady=10, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True)

        # Scrollbar
        scrollbar = tk.Scrollbar(text_frame, command=text_widget.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)

        # Load dữ liệu
        self._load_my_leaves_to_text(text_widget)

        # Nút đóng
        close_btn = tk.Button(dialog, text="Đóng", command=dialog.destroy,
                            bg=self.colors['accent_red'], fg="white", font=("Segoe UI", 10, "bold"),
                            padx=20, pady=8, cursor="hand2")
        close_btn.pack(pady=(0, 15))

    def _load_my_leaves_to_text(self, text_widget):
        """Tải và hiển thị danh sách nghỉ phép"""
        text_widget.delete("1.0", tk.END)
        text_widget.insert("1.0", "Đang tải danh sách nghỉ phép...\n")
        text_widget.update()

        leaves = self.main_app.api_client.get_my_leaves()

        text_widget.delete("1.0", tk.END)

        if not leaves:
            text_widget.insert("1.0", "\n\n     Bạn chưa có đơn xin nghỉ phép nào.\n", "center")
            text_widget.tag_config("center", justify="center", font=("Segoe UI", 11))
            return

        header = "═" * 80 + "\n"
        header += "                 DANH SÁCH ĐƠN NGHỈ PHÉP\n"
        header += "═" * 80 + "\n\n"
        text_widget.insert("1.0", header)

        for i, leave in enumerate(leaves, 1):
            status = leave.get('status', 'UNKNOWN')
            emoji = {"APPROVED": "Approved", "REJECTED": "Rejected", "PENDING": "Pending"}.get(status, "Unknown")
            color_tag = status.lower()

            line = f"  #{i}  ID: {leave.get('id')}\n"
            line += f"      Ngày: {leave.get('leaveDate')}\n"
            line += f"      Loại: {leave.get('leaveType')}\n"
            line += f"      Trạng thái: {emoji} {status}\n"
            line += f"      Lý do: {leave.get('reason')}\n"
            line += "  " + "─" * 70 + "\n\n"

            text_widget.insert("end", line)

    def employee_change_password(self):
        """Employee: Change own password"""
        if not self.main_app.employee_logged_in:
            messagebox.showwarning("Login Required", "Please login as employee first")
            return

        dialog = BaseDialog(
            self.main_app.root,
            "🔐 Change My Password",
            "400x350",
            self.colors['accent_blue'],
            self.colors
        )

        # Employee info
        emp_info = tk.Label(dialog.content,
            text=f"Employee: {getattr(self.main_app.api_client, 'employee_code', 'N/A')} - {getattr(self.main_app.api_client, 'full_name', 'Unknown')}",
            font=("Segoe UI", 11),
            bg=self.colors['bg_dark'], fg=self.colors['accent_green'])
        emp_info.pack(pady=(0, 20))

        old_pwd_entry = dialog.create_input_field(dialog.content, "Current Password", show="*")
        old_pwd_entry.focus()
        new_pwd_entry = dialog.create_input_field(dialog.content, "New Password", show="*")
        confirm_pwd_entry = dialog.create_input_field(dialog.content, "Confirm New Password", show="*")

        def do_change():
            old_pwd = old_pwd_entry.get().strip()
            new_pwd = new_pwd_entry.get().strip()
            confirm_pwd = confirm_pwd_entry.get().strip()

            if not old_pwd or not new_pwd:
                dialog.show_error("Please fill all fields")
                return

            if len(new_pwd) < 6:
                dialog.show_error("Password must be at least 6 characters")
                return

            if new_pwd != confirm_pwd:
                dialog.show_error("New passwords do not match")
                return

            if old_pwd == new_pwd:
                dialog.show_error("New password must be different from current")
                return

            emp_code = getattr(self.main_app.api_client, 'employee_code', '')
            if self.main_app.api_client.change_password(emp_code, old_pwd, new_pwd):
                dialog.show_info("Your password has been changed successfully")
                dialog.close()
            else:
                dialog.show_error("Change failed - check current password")

        # Key bindings
        old_pwd_entry.bind('<Return>', lambda e: new_pwd_entry.focus())
        new_pwd_entry.bind('<Return>', lambda e: confirm_pwd_entry.focus())
        confirm_pwd_entry.bind('<Return>', lambda e: do_change())

        dialog.create_buttons("Change Password", do_change, self.colors['accent_blue'])