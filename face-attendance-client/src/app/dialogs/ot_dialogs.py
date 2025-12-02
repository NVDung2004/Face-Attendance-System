import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime
from CTkMessagebox import CTkMessagebox


class OtDialogs:
    def __init__(self, main_app):
        self.main_app = main_app
        self.colors = {
            'bg_primary': "#1a1a1a",  # Dark background
            'bg_secondary': "#2a2a2a",  # Darker gray
            'bg_tertiary': "#333333",  # Card background
            'text_primary': "#ffffff",  # White text
            'text_secondary': "#b0b0b0",  # Light gray text
            'accent_primary': "#7c3aed",  # Purple
            'accent_hover': "#8d4afd",  # Brighter purple on hover
            'accent_teal': "#06d6a0",  # Vibrant teal for approved
            'accent_red': "#ff4757",  # Vibrant red for rejected
            'accent_pending': "#ffa502",  # Vibrant orange for pending
            'border': "#404040"  # Dark border
        }

    def _require_login(self):
        """Bắt buộc phải đăng nhập nhân viên + có token mới được dùng OT"""
        if not self.main_app.employee_logged_in or not self.main_app.api_client.access_token:
            CTkMessagebox(
                title="Yêu cầu đăng nhập",
                message="Bạn phải đăng nhập nhân viên để sử dụng chức năng OT!",
                icon="warning"
            )
            self.main_app.employee_login()
            return False
        return True

    def _get_status_text(self, status):
        """Convert status code to Vietnamese text"""
        return {"PENDING": "Chờ duyệt", "APPROVED": "Đã duyệt", "REJECTED": "Bị từ chối"}.get(status, status)

    def _create_button(self, parent, text, command, is_primary=True, **kwargs):
        """Helper to create consistent buttons"""
        return ctk.CTkButton(
            parent, text=text, command=command, font=("Segoe UI", 13, "bold"),
            fg_color=self.colors['accent_primary'] if is_primary else self.colors['bg_tertiary'],
            hover_color=self.colors['accent_hover'] if is_primary else self.colors['accent_primary'],
            text_color="white", height=45, corner_radius=6, **kwargs
        )

    # ====================== TẠO YÊU CẦU OT ======================
    def show_create_ot_dialog(self):
        if not self._require_login():
            return

        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Tạo yêu cầu OT")
        dialog.geometry("600x700")
        dialog.configure(fg_color=self.colors['bg_primary'])
        dialog.resizable(False, False)
        dialog.grab_set()

        header = ctk.CTkLabel(
            dialog,
            text="Tạo Yêu Cầu Làm Thêm Giờ",
            font=("Segoe UI", 20, "bold"),
            text_color=self.colors['text_primary']
        )
        header.pack(pady=(25, 10))

        divider = ctk.CTkFrame(dialog, height=1, fg_color=self.colors['border'])
        divider.pack(fill=ctk.X, padx=25, pady=(0, 20))

        content_frame = ctk.CTkScrollableFrame(
            dialog,
            fg_color=self.colors['bg_primary'],
            corner_radius=0
        )
        content_frame.pack(fill=ctk.BOTH, expand=True, padx=0, pady=0)

        # ==================== NGÀY LÀM THÊM ====================
        date_label = ctk.CTkLabel(
            content_frame,
            text="Ngày làm thêm",
            font=("Segoe UI", 13, "bold"),
            text_color=self.colors['text_primary']
        )
        date_label.pack(anchor="w", padx=25, pady=(20, 12))

        date_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        date_frame.pack(anchor="w", padx=25, pady=5)

        now = datetime.now()

        day_var = ctk.StringVar(value=f"{now.day:02d}")
        month_var = ctk.StringVar(value=f"{now.month:02d}")
        year_var = ctk.StringVar(value=str(now.year))

        for var, values, width in [
            (day_var, [f"{d:02d}" for d in range(1, 32)], 70),
            (month_var, [f"{m:02d}" for m in range(1, 13)], 70),
            (year_var, [str(now.year + i) for i in range(-1, 4)], 90)  # cho chọn ±1 năm
        ]:
            combo = ctk.CTkComboBox(
                date_frame, variable=var, values=values, width=width,
                fg_color=self.colors['bg_secondary'], text_color=self.colors['text_primary'],
                button_color=self.colors['accent_primary'], border_color=self.colors['border'],
                border_width=1, font=("Segoe UI", 12)
            )
            combo.pack(side=ctk.LEFT, padx=8)

        # ==================== SỐ GIỜ & LÝ DO ====================
        hours_label = ctk.CTkLabel(content_frame, text="Số giờ OT", font=("Segoe UI", 13, "bold"), text_color=self.colors['text_primary'])
        hours_label.pack(anchor="w", padx=25, pady=(20, 12))

        hours_entry = ctk.CTkEntry(
            content_frame, placeholder_text="Ví dụ: 2.0", font=("Segoe UI", 12),
            fg_color=self.colors['bg_secondary'], text_color=self.colors['text_primary'],
            placeholder_text_color=self.colors['text_secondary'], border_color=self.colors['border'],
            border_width=1, height=42
        )
        hours_entry.insert(0, "2.0")
        hours_entry.pack(padx=25, pady=5, fill=ctk.X)

        reason_label = ctk.CTkLabel(content_frame, text="Lý do làm thêm", font=("Segoe UI", 13, "bold"), text_color=self.colors['text_primary'])
        reason_label.pack(anchor="w", padx=25, pady=(20, 12))

        reason_text = ctk.CTkTextbox(
            content_frame, height=120, font=("Segoe UI", 12),
            fg_color=self.colors['bg_secondary'], text_color=self.colors['text_primary'],
            border_color=self.colors['border'], border_width=1
        )
        reason_text.pack(padx=25, pady=5, fill=ctk.BOTH, expand=True)

        # ==================== NÚT GỬI (truyền thêm 3 biến ngày) ====================
        button_frame = ctk.CTkFrame(dialog, fg_color=self.colors['bg_primary'])
        button_frame.pack(pady=20, fill=ctk.X, padx=25)

        self._create_button(
            button_frame,
            "Gửi Yêu Cầu OT",
            lambda: self._submit_ot(hours_entry, reason_text, dialog, day_var, month_var, year_var)
        ).pack(fill=ctk.X)

    def _submit_ot(self, hours_entry, reason_text, dialog, day_var, month_var, year_var):
        date_str = f"{year_var.get()}-{month_var.get()}-{day_var.get()}"
        hours = hours_entry.get().strip()
        reason = reason_text.get("1.0", ctk.END).strip()

        if not all([date_str, hours, reason]):
            CTkMessagebox(title="Lỗi", message="Vui lòng điền đầy đủ thông tin!", icon="warning")
            return

        try:
            hours_float = float(hours)
            if hours_float <= 0:
                raise ValueError
        except:
            CTkMessagebox(title="Lỗi", message="Số giờ phải là số dương!", icon="warning")
            return

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            CTkMessagebox(title="Lỗi", message="Ngày không hợp lệ!", icon="warning")
            return

        # Gửi request
        if self.main_app.api_client.create_ot_request(f"{date_str}T00:00:00", str(hours_float), reason):
            CTkMessagebox(title="Thành công", message="Đã gửi yêu cầu OT thành công!", icon="check")
            dialog.destroy()
        else:
            CTkMessagebox(title="Thất bại", message="Gửi yêu cầu thất bại! Kiểm tra kết nối.", icon="cancel")

    # ====================== XEM LỊCH SỬ OT ======================
    def show_my_ot_requests(self):
        if not self._require_login():
            return

        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Lịch sử yêu cầu OT")
        dialog.geometry("1200x750")
        dialog.configure(fg_color=self.colors['bg_primary'])
        dialog.grab_set()

        header = ctk.CTkLabel(
            dialog,
            text="Lịch Sử Yêu Cầu Làm Thêm Giờ",
            font=("Segoe UI", 20, "bold"),
            text_color=self.colors['text_primary']
        )
        header.pack(pady=(25, 10))

        divider = ctk.CTkFrame(dialog, height=1, fg_color=self.colors['border'])
        divider.pack(fill=ctk.X, padx=25, pady=(0, 20))

        columns = ("ID", "Ngày", "Giờ", "Lý do", "Trạng thái", "Ghi chú", "Duyệt bởi", "Thời gian")
        
        tree_style = ttk.Style()
        tree_style.theme_use('clam')
        tree_style.configure('Treeview', background=self.colors['bg_secondary'], foreground=self.colors['text_primary'],
                            fieldbackground=self.colors['bg_secondary'], font=("Segoe UI", 11), rowheight=48)
        tree_style.configure('Treeview.Heading', background=self.colors['bg_tertiary'], foreground=self.colors['text_primary'],
                            font=("Segoe UI", 12, "bold"), relief='flat')
        tree_style.map('Treeview', background=[('selected', self.colors['accent_primary'])])

        tree_style.configure('APPROVED.Treeview', foreground="#ffffff", background=self.colors['accent_teal'])
        tree_style.configure('REJECTED.Treeview', foreground="#ffffff", background=self.colors['accent_red'])
        tree_style.configure('PENDING.Treeview', foreground="#1a1a1a", background=self.colors['accent_pending'])

        tree = ttk.Treeview(dialog, columns=columns, show="headings", height=22, style='Treeview')

        col_widths = {"ID": 80, "Ngày": 100, "Giờ": 80, "Lý do": 250, "Trạng thái": 120, "Ghi chú": 150, "Duyệt bởi": 120, "Thời gian": 120}
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=col_widths.get(col, 100), anchor=ctk.CENTER)

        tree.pack(fill=ctk.BOTH, expand=True, padx=20, pady=15)

        requests = self.main_app.api_client.get_my_ot_requests() or []
        for req in requests:
            status = req.get('status', 'PENDING')
            tree.insert("", ctk.END, values=(
                req.get('otRequestId', '-'),
                req.get('requestDate', '')[:10],
                req.get('requestHours', '-'),
                req.get('reason', ''),
                self._get_status_text(status),
                req.get('adminNote', ''),
                req.get('processedByFullName', '-'),
                req.get('processedAt', '')[:16].replace("T", " ") if req.get('processedAt') else '-'
            ), tags=(status,))

        self._create_button(dialog, "Đóng", dialog.destroy, False).pack(pady=20, padx=20, fill=ctk.X)

    # ====================== ADMIN: XEM TẤT CẢ YÊU CẦU OT ======================
    def show_all_ot_requests(self, status_filter=None):
        if not self.main_app.admin_logged_in:
            CTkMessagebox(title="Quyền truy cập", message="Chỉ Admin được xem danh sách này!", icon="warning")
            return

        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Quản lý OT - Admin")
        dialog.geometry("1400x800")
        dialog.configure(fg_color=self.colors['bg_primary'])
        dialog.grab_set()

        header = ctk.CTkLabel(dialog, text="Danh Sách Yêu Cầu Làm Thêm Giờ", font=("Segoe UI", 20, "bold"), text_color=self.colors['text_primary'])
        header.pack(pady=(25, 10), padx=25)

        divider = ctk.CTkFrame(dialog, height=1, fg_color=self.colors['border'])
        divider.pack(fill=ctk.X, padx=25, pady=(0, 15))

        filter_frame = ctk.CTkFrame(dialog, fg_color=self.colors['bg_secondary'], corner_radius=6)
        filter_frame.pack(padx=25, pady=(0, 15), fill=ctk.X)

        filter_label = ctk.CTkLabel(filter_frame, text="Lọc theo trạng thái:", font=("Segoe UI", 12, "bold"), text_color=self.colors['text_primary'])
        filter_label.pack(side=ctk.LEFT, padx=20, pady=15)

        filter_var = ctk.StringVar(value="ALL")
        filter_box = ctk.CTkComboBox(filter_frame, variable=filter_var, values=["ALL", "PENDING", "APPROVED", "REJECTED"],
                                    width=150, fg_color=self.colors['bg_tertiary'], text_color=self.colors['text_primary'],
                                    button_color=self.colors['accent_primary'], border_color=self.colors['border'], border_width=1)
        filter_box.pack(side=ctk.LEFT, padx=10, pady=15)

        columns = ("ID", "Mã NV", "Họ tên", "Ngày OT", "Giờ", "Lý do", "Trạng thái", "Ghi chú", "Duyệt bởi")
        
        tree_style = ttk.Style()
        tree_style.theme_use('clam')
        tree_style.configure('Admin.Treeview', background=self.colors['bg_secondary'], foreground=self.colors['text_primary'],
                            fieldbackground=self.colors['bg_secondary'], font=("Segoe UI", 11), rowheight=48)
        tree_style.configure('Admin.Treeview.Heading', background=self.colors['bg_tertiary'], foreground=self.colors['text_primary'],
                            font=("Segoe UI", 12, "bold"), relief='flat')
        tree_style.map('Admin.Treeview', background=[('selected', self.colors['accent_primary'])])

        tree_style.configure('APPROVED.Admin.Treeview', foreground="#ffffff", background=self.colors['accent_teal'])
        tree_style.configure('REJECTED.Admin.Treeview', foreground="#ffffff", background=self.colors['accent_red'])
        tree_style.configure('PENDING.Admin.Treeview', foreground="#1a1a1a", background=self.colors['accent_pending'])

        tree = ttk.Treeview(dialog, columns=columns, show="headings", height=22, style='Admin.Treeview')

        col_widths = {"ID": 80, "Mã NV": 90, "Họ tên": 150, "Ngày OT": 110, "Giờ": 80, "Lý do": 200, "Trạng thái": 120, "Ghi chú": 150, "Duyệt bởi": 120}
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=col_widths.get(col, 100), anchor=ctk.CENTER)

        tree.pack(fill=ctk.BOTH, expand=True, padx=20, pady=15)

        def load_data(status=None):
            for item in tree.get_children():
                tree.delete(item)

            requests = self.main_app.api_client.get_all_ot_requests(status) or []
            for req in requests:
                req_status = req.get('status', 'PENDING')
                tree.insert("", ctk.END, values=(
                    req.get('otRequestId'),
                    req.get('requesterEmployeeCode'),
                    req.get('requesterFullName'),
                    req.get('requestDate', '')[:10],
                    req.get('requestHours'),
                    (req.get('reason') or '')[:40] + "..." if len(req.get('reason') or '') > 40 else req.get('reason'),
                    self._get_status_text(req_status),
                    req.get('adminNote') or '-',
                    req.get('processedByFullName', '-')
                ), tags=(req_status,))

        def on_double_click(event):
            if tree.selection():
                req_id = tree.item(tree.selection()[0], "values")[0]
                self.show_update_ot_status_dialog(int(req_id))

        tree.bind("<Double-1>", on_double_click)
        filter_var.trace("w", lambda *args: load_data(filter_var.get() if filter_var.get() != "ALL" else None))
        load_data()

        self._create_button(dialog, "Đóng", dialog.destroy, False).pack(pady=20, padx=20, fill=ctk.X)

    # ====================== ADMIN: DUYỆT / TỪ CHỐI ======================
    def show_update_ot_status_dialog(self, request_id):
        if not self.main_app.admin_logged_in:
            return

        req = self.main_app.api_client.get_ot_request_detail(request_id)
        if not req:
            CTkMessagebox(title="Lỗi", message="Không tìm thấy yêu cầu!", icon="cancel")
            return

        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title(f"Xử lý OT ID: {request_id}")
        dialog.geometry("650x750")
        dialog.configure(fg_color=self.colors['bg_primary'])
        dialog.grab_set()

        header = ctk.CTkLabel(dialog, text="Chi Tiết & Xử Lý Yêu Cầu OT", font=("Segoe UI", 18, "bold"), text_color=self.colors['text_primary'])
        header.pack(pady=(25, 10))

        divider = ctk.CTkFrame(dialog, height=1, fg_color=self.colors['border'])
        divider.pack(fill=ctk.X, padx=25, pady=(0, 15))

        info_frame = ctk.CTkFrame(dialog, fg_color=self.colors['bg_secondary'], corner_radius=8)
        info_frame.pack(padx=25, pady=10, fill=ctk.BOTH)

        info_text = f"""Mã Nhân Viên:  {req.get('requesterEmployeeCode')}
Họ Tên:  {req.get('requesterFullName')}
Ngày Làm Thêm:  {req.get('requestDate', '')[:10]}
Số Giờ:  {req.get('requestHours')}
Lý Do:  {req.get('reason')}
Trạng Thái:  {self._get_status_text(req.get('status'))}"""

        info_label = ctk.CTkLabel(info_frame, text=info_text, font=("Segoe UI", 12), text_color=self.colors['text_primary'], justify=ctk.LEFT)
        info_label.pack(padx=25, pady=25, anchor="w")

        action_label = ctk.CTkLabel(dialog, text="Chọn Hành Động", font=("Segoe UI", 13, "bold"), text_color=self.colors['text_primary'])
        action_label.pack(anchor="w", padx=25, pady=(20, 12))

        action_var = ctk.StringVar(value="APPROVED")

        for label, value, color in [("Duyệt", "APPROVED", self.colors['accent_teal']),
                                     ("Từ chối", "REJECTED", self.colors['accent_red'])]:
            radio = ctk.CTkRadioButton(dialog, text=label, variable=action_var, value=value,
                                      font=("Segoe UI", 12), text_color=self.colors['text_primary'],
                                      border_color=color, fg_color=color)
            radio.pack(anchor="w", padx=40, pady=8)

        note_label = ctk.CTkLabel(dialog, text="Ghi chú (tùy chọn)", font=("Segoe UI", 12, "bold"), text_color=self.colors['text_primary'])
        note_label.pack(anchor="w", padx=25, pady=(20, 12))

        note_text = ctk.CTkTextbox(dialog, height=120, font=("Segoe UI", 11),
                                  fg_color=self.colors['bg_secondary'], text_color=self.colors['text_primary'],
                                  border_color=self.colors['border'], border_width=1)
        note_text.pack(padx=25, pady=5, fill=ctk.BOTH, expand=True)

        button_frame = ctk.CTkFrame(dialog, fg_color=self.colors['bg_primary'])
        button_frame.pack(pady=20, fill=ctk.X, padx=25)

        def submit_action():
            note = note_text.get("1.0", ctk.END).strip()
            status = action_var.get()
            if self.main_app.api_client.update_ot_request_status(request_id, status, note):
                CTkMessagebox(title="Thành công", message=f"Đã {self._get_status_text(status).lower()} yêu cầu!", icon="check")
                dialog.destroy()
            else:
                CTkMessagebox(title="Lỗi", message="Cập nhật thất bại!", icon="cancel")

        submit = ctk.CTkButton(button_frame, text="Xác Nhận", command=submit_action,
                              font=("Segoe UI", 13, "bold"), fg_color=self.colors['accent_primary'],
                              hover_color=self.colors['accent_hover'], height=45, corner_radius=6)
        submit.pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=5)

        cancel = ctk.CTkButton(button_frame, text="Hủy", command=dialog.destroy,
                              font=("Segoe UI", 13, "bold"), fg_color=self.colors['bg_tertiary'],
                              hover_color=self.colors['accent_primary'], height=45, corner_radius=6)
        cancel.pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=5)
