import tkinter as tk
from threading import Thread

class HeaderComponent:
    """Header Component - Giao diện sạch & Tối giản"""
    
    def __init__(self, parent, colors):
        self.colors = colors
        self.current_shift_start = "08:00"
        self.current_shift_end = "17:00"
        self.api_client = None
        self.loading_attempted = False
        self.setup_header(parent)
    
    def setup_header(self, parent):
        """Khởi tạo giao diện Header"""
        header = tk.Frame(parent, bg=self.colors['bg_card'], height=72)
        header.pack(fill=tk.X, padx=16, pady=(16, 12))
        header.pack_propagate(False)
        
        # --- Phần bên trái: Tiêu đề ---
        left_header = tk.Frame(header, bg=self.colors['bg_card'])
        left_header.pack(side=tk.LEFT, fill=tk.Y, padx=20, pady=14)
        
        title = tk.Label(
            left_header, 
            text="FACE ATTENDANCE",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['bg_card'], 
            fg=self.colors['text_primary']
        )
        title.pack(anchor=tk.W)
        
        # Removed subtitle for cleaner header
        
        # --- Phần bên phải: Các Badge trạng thái ---
        right_header = tk.Frame(header, bg=self.colors['bg_card'])
        right_header.pack(side=tk.RIGHT, fill=tk.Y, padx=20, pady=14)
        
        badge_frame = tk.Frame(right_header, bg=self.colors['bg_card'])
        badge_frame.pack(side=tk.RIGHT)
        
        # 1. Badge Nút Đăng xuất (Chỉ hiện khi cần thiết - Admin)
        self.signout_btn = tk.Button(
            badge_frame,
            text="Sign Out",
            font=("Segoe UI", 8, "bold"),
            bg=self.colors['accent_red'],
            fg="white",
            bd=0,
            activebackground=self.colors['accent_red'],
            command=lambda: getattr(self, 'main_app', None) and getattr(self.main_app, 'logout', lambda: None)()
        )
        
        # 2. Badge Thông tin đăng nhập (Mặc định ẩn)
        self.login_badge = tk.Label(
            badge_frame, 
            text="",
            font=("Segoe UI", 9),
            bg=self.colors['bg_card_light'], 
            fg=self.colors['text_secondary'],
            padx=10, pady=4
        )
        # Không pack ngay lập tức, chỉ pack khi đã login
        
        # 3. Badge Trạng thái (Idle/Active) - với hiệu ứng màu
        self.mode_badge = tk.Label(
            badge_frame, 
            text="Idle",
            font=("Segoe UI", 10, "bold"),
            bg="#333333", 
            fg="#888888",
            padx=12, pady=6,
            relief=tk.FLAT,
            borderwidth=0
        )
        self.mode_badge.pack(side=tk.RIGHT, padx=(10, 0))
        
        # 4. Badge Ca làm việc - hiển thị thời gian
        self.shift_time_badge = tk.Label(
            badge_frame,
            text=f"{self.current_shift_start} - {self.current_shift_end}",
            font=("Segoe UI", 10, "bold"),
            bg="#2a5f4a",
            fg="#00ff88",
            padx=12, pady=6,
            relief=tk.FLAT,
            borderwidth=0
        )
        self.shift_time_badge.pack(side=tk.RIGHT, padx=(0, 10))

    def set_api_client(self, api_client):
        """Thiết lập API client và tải giờ làm việc"""
        self.api_client = api_client
        self.shift_time_badge.after(500, self.load_shift_time_from_api)

    def set_main_app(self, main_app):
        """Lưu tham chiếu main app để gọi logout"""
        self.main_app = main_app
    
    def load_shift_time_from_api(self):
        """Tải thông tin ca làm việc từ server (chạy ngầm)"""
        if self.loading_attempted:
            return
        
        self.loading_attempted = True
        
        def fetch_shift_time():
            try:
                self.shift_time_badge.after(0, lambda: self.shift_time_badge.config(text="Loading..."))
                
                if not self.api_client or not hasattr(self.api_client, 'get_public_shift_time'):
                    self._reset_to_default()
                    return
                
                shift_data = self.api_client.get_current_shift_time()
                
                if shift_data and shift_data.get('status') != 'error':
                    start_time = shift_data.get('startTime', '08:00')
                    end_time = shift_data.get('endTime', '17:00')
                    status = shift_data.get('status', 'unknown')
                    
                    source = "Server" if status in ['default', 'active'] else "Default"
                    
                    self.shift_time_badge.after(0, lambda st=start_time, et=end_time, s=source: 
                                              self.update_shift_time_display(st, et, None, s))
                else:
                    self._reset_to_default()
                
            except Exception:
                self._reset_to_default()
            finally:
                self.shift_time_badge.after(60000, lambda: setattr(self, 'loading_attempted', False))
        
        Thread(target=fetch_shift_time, daemon=True).start()
    
    def _reset_to_default(self):
        """Reset về giờ mặc định khi lỗi"""
        def update_ui():
            self.update_shift_time_display("08:00", "17:00", None, "Default")
        self.shift_time_badge.after(0, update_ui)
    
    def update_shift_time_display(self, start_time=None, end_time=None, updated_at=None, source=None):
        """Cập nhật hiển thị giờ làm việc lên UI"""
        try:
            if start_time is None or end_time is None:
                if self.api_client and hasattr(self.api_client, 'get_public_shift_time'):
                    shift_data = self.api_client.get_public_shift_time()
                    if shift_data:
                        start_time = shift_data.get('startTime', '08:00')
                        end_time = shift_data.get('endTime', '17:00')
                        source = "Server"
                    else:
                        start_time, end_time, source = "08:00", "17:00", "Default"
                else:
                    start_time, end_time, source = "08:00", "17:00", "Default"
            
            self.current_shift_start = start_time
            self.current_shift_end = end_time
            
            display_text = f"{start_time} - {end_time}"
            self.shift_time_badge.config(text=display_text)
            
            # Đổi màu badge dựa theo nguồn dữ liệu
            if source == "Admin":
                self.shift_time_badge.config(bg=self.colors['accent_blue'], fg="white")
            elif source == "Server":
                self.shift_time_badge.config(bg=self.colors['accent_green'], fg="white")
            else:
                self.shift_time_badge.config(
                    bg=self.colors['bg_card_light'],
                    fg=self.colors['text_secondary']
                )
            
            self.shift_time_badge.update_idletasks()
            
        except Exception:
            self.shift_time_badge.config(text="Error", bg=self.colors['accent_red'], fg="white")
    
    def update_login_status(self, admin_logged_in, employee_logged_in, api_client):
        """Cập nhật badge đăng nhập: Ẩn nếu chưa đăng nhập"""
        if admin_logged_in:
            # ADMIN: Hiện badge Admin + Nút SignOut
            self.login_badge.config(
                text="Admin",
                bg=self.colors['accent_red'], 
                fg="white"
            )
            self.login_badge.pack(side=tk.RIGHT, padx=(6, 0))
            
            try:
                self.signout_btn.pack(side=tk.RIGHT, padx=(6, 0))
            except Exception: pass
            
        elif employee_logged_in:
            # NHÂN VIÊN: Hiện Tên + Ẩn nút SignOut
            name = getattr(api_client, 'full_name', 'Employee')
            display_name = name if len(name) <= 12 else name[:9] + "..."
            
            self.login_badge.config(
                text=display_name,
                bg=self.colors['accent_green'], 
                fg="white"
            )
            self.login_badge.pack(side=tk.RIGHT, padx=(6, 0))
            
            try:
                self.signout_btn.pack_forget()
            except Exception: pass
            
        else:
            # CHƯA ĐĂNG NHẬP: Ẩn toàn bộ badge thông tin user
            self.login_badge.pack_forget()
            try:
                self.signout_btn.pack_forget()
            except Exception: pass
    
    def update_shift_time(self, start_time, end_time, updated_by="Admin"):
        """Wrapper cập nhật giờ làm việc"""
        self.update_shift_time_display(start_time, end_time, None, updated_by)
    
    def get_current_shift_time(self):
        """Lấy giờ làm việc hiện tại"""
        return {
            'start_time': self.current_shift_start,
            'end_time': self.current_shift_end
        }
    
    def update_mode_badge(self, mode_text, bg_color, fg_color):
        """Cập nhật badge trạng thái mode với màu động"""
        try:
            self.mode_badge.configure(text=mode_text, bg=bg_color, fg=fg_color)
        except Exception as e:
            print(f"Error updating mode badge: {e}")
    
    def set_mode_idle(self):
        """Set mode badge to Idle (Xám)"""
        self.update_mode_badge("Idle", "#333333", "#888888")
    
    def set_mode_active(self):
        """Set mode badge to Active (Xanh)"""
        self.update_mode_badge("ACTIVE", "#1a5f3f", "#00ff88")
    
    def set_mode_testing(self):
        """Set mode badge to Testing (Xanh dương)"""
        self.update_mode_badge("TESTING", "#1a4a6f", "#00ccff")
    
    def reset_shift_time_to_default(self):
        """Reset về mặc định"""
        self.update_shift_time_display("08:00", "17:00", None, "Default")