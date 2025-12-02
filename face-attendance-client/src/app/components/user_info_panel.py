"""User info panel showing recognized user details."""

import tkinter as tk
from datetime import datetime, date

class UserInfoPanelComponent:
    """User info panel hiển thị thông tin người dùng được nhận diện"""
    
    def __init__(self, parent, colors):
        self.colors = colors
        self.info_cards = {}
        self.setup_panel(parent)
    
    def setup_panel(self, parent):
        """Thiết lập giao diện panel thông tin người dùng"""
        # Tiêu đề
        header = tk.Frame(parent, bg=self.colors['bg_card'])
        header.pack(fill=tk.X, padx=15, pady=8)
        
        tk.Label(header, text="RECOGNIZED USER", 
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(anchor=tk.W)
        
        # Khung avatar người dùng
        self.avatar_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        self.avatar_frame.pack(fill=tk.X, padx=15, pady=5)
        
        self.avatar_label = tk.Label(self.avatar_frame, 
                                    text="USER",
                                    font=("Segoe UI", 36),
                                    bg=self.colors['bg_card_light'],
                                    fg=self.colors['text_muted'],
                                    width=5, height=1)
        self.avatar_label.pack(pady=5)
        
        # Tên người dùng
        self.user_name_label = tk.Label(parent, text="Waiting for scan...",
                                       font=("Segoe UI", 14, "bold"),
                                       bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        self.user_name_label.pack(pady=3)
        
        # Khung trạng thái
        self.status_badge_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        self.status_badge_frame.pack(pady=5)
        
        self.user_status_badge = tk.Label(self.status_badge_frame, text="--",
                                         font=("Segoe UI", 9, "bold"),
                                         bg=self.colors['bg_card_light'],
                                         fg=self.colors['text_muted'],
                                         padx=12, pady=3)
        self.user_status_badge.pack()
        
        # Đường phân cách
        tk.Frame(parent, bg=self.colors['border'], height=1).pack(fill=tk.X, padx=15, pady=10)
        
        # Container chứa các thẻ thông tin
        self.info_container = tk.Frame(parent, bg=self.colors['bg_card'])
        self.info_container.pack(fill=tk.BOTH, expand=True, padx=12)
        
        # Tạo các thẻ thông tin
        self.create_info_card("employee_code", "Employee Code", "--")
        self.create_info_card("department", "Department", "--")
        self.create_info_card("position", "Position", "--")
        self.create_info_card("date", "Date", "--")
        self.create_info_card("check_in", "Check-in Time", "--")
        self.create_info_card("check_out", "Check-out Time", "--")
        self.create_info_card("work_hours", "Work Duration", "--")
        
        print(f"Đã tạo các thẻ thông tin: {list(self.info_cards.keys())}")
        
        # Khung hiển thị hành động cuối
        self.last_action_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        self.last_action_frame.pack(fill=tk.X, padx=12, pady=10)
        
        self.last_action_label = tk.Label(self.last_action_frame,
                                         text="",
                                         font=("Segoe UI", 8),
                                         bg=self.colors['bg_card'],
                                         fg=self.colors['text_muted'],
                                         wraplength=200)
        self.last_action_label.pack()
    
    def create_info_card(self, key, label, value):
        """Tạo một thẻ thông tin"""
        card = tk.Frame(self.info_container, bg=self.colors['bg_card_light'])
        card.pack(fill=tk.X, pady=2)
        
        tk.Label(card, text=label, font=("Segoe UI", 8),
                bg=self.colors['bg_card_light'], fg=self.colors['text_muted']).pack(anchor=tk.W, padx=8, pady=(4, 0))
        
        value_label = tk.Label(card, text=value, font=("Segoe UI", 10, "bold"),
                              bg=self.colors['bg_card_light'], fg=self.colors['text_primary'])
        value_label.pack(anchor=tk.W, padx=8, pady=(0, 4))
        
        self.info_cards[key] = value_label
    
    def update_user_info(self, result):
        """Cập nhật thông tin người dùng với kết quả nhận diện"""
        if not result:
            print("Không có kết quả để cập nhật")
            return
        
        print(f"Bắt đầu cập nhật UI cho: {result.get('fullName', 'Unknown')}")
        
        # Lấy thông tin từ kết quả
        name = result.get('fullName', 'Unknown')
        code = result.get('employeeCode', 'N/A')
        status = result.get('attendanceStatus', 'N/A')
        check_in = result.get('checkInTime', '')
        check_out = result.get('checkOutTime', '')
        
        # Lấy thông tin phòng ban và chức vụ
        department = result.get('department', 'Chưa xác định')
        position = result.get('position', 'Chưa xác định')
        
        print(f"Dữ liệu trích xuất: Department='{department}', Position='{position}'")
        
        shift_start = result.get('shiftStart', result.get('startTime', ''))
        
        # Định dạng thời gian
        check_in_display = self._format_time(check_in)
        check_out_display = self._format_time(check_out)
        
        # Tính thời gian làm việc
        work_duration = self._calculate_work_duration(check_in, check_out)
        
        # Tính số phút trễ
        late_minutes = self._calculate_late_minutes(shift_start, check_in)
        
        # Cập nhật avatar
        self._update_avatar(name)
        
        # Cập nhật tên
        self.user_name_label.config(text=name)
        print(f"Đã cập nhật tên: {name}")
        
        # Cập nhật trạng thái
        self._update_status_badge(status)
        print(f"Đã cập nhật trạng thái: {status}")
        
        # Cập nhật hàng loạt các thẻ thông tin
        self._batch_update_cards(code, department, position, check_in_display, 
                               check_out_display, work_duration, late_minutes)
        
        # Cập nhật hành động cuối
        self._update_last_action(check_out, check_in_display, check_out_display, late_minutes)
        
        # Buộc làm mới giao diện
        self._force_ui_refresh()
        
        print(f"Hoàn thành cập nhật UI cho {name}")

    def _batch_update_cards(self, code, department, position, check_in_display, 
                           check_out_display, work_duration, late_minutes):
        """Cập nhật hàng loạt các thẻ thông tin với debug"""
        
        print(f"Đang cập nhật thẻ với department='{department}', position='{position}'")
        
        # Cập nhật tất cả thẻ
        updates = {
            'employee_code': code,
            'department': department,
            'position': position,
            'date': str(date.today()),
            'check_in': check_in_display,
            'check_out': check_out_display,
            'work_hours': work_duration,
        }
        
        for key, value in updates.items():
            if key in self.info_cards:
                self.info_cards[key].config(text=value)
                print(f"   Đã cập nhật {key}: '{value}'")
            else:
                print(f"   Không tìm thấy thẻ '{key}'!")
        
        # Màu đặc biệt cho check-in trễ
        if late_minutes > 0:
            self.info_cards['check_in'].config(fg=self.colors['accent_orange'])
        else:
            self.info_cards['check_in'].config(fg=self.colors['text_primary'])

    def _force_ui_refresh(self):
        """Buộc làm mới giao diện ngay lập tức"""
        try:
            # Cập nhật tất cả widget ngay lập tức
            for widget in [self.user_name_label, self.user_status_badge]:
                widget.update_idletasks()
            
            # Cập nhật tất cả thẻ thông tin
            for card in self.info_cards.values():
                card.update_idletasks()
                
            # Cập nhật container cha
            self.info_container.update_idletasks()
            
            print("Hoàn thành làm mới UI")
            
        except Exception as e:
            print(f"Lỗi làm mới UI: {e}")
    
    def reset_user_info(self):
        """Đặt lại panel thông tin người dùng về trạng thái mặc định"""
        self.avatar_label.config(text="USER",
                                bg=self.colors['bg_card_light'],
                                fg=self.colors['text_muted'])
        self.user_name_label.config(text="Waiting for scan...")
        self.user_status_badge.config(text="--",
                                     bg=self.colors['bg_card_light'],
                                     fg=self.colors['text_muted'])
        
        for key in self.info_cards:
            self.info_cards[key].config(text="--")
            
        self.last_action_label.config(text="")
    
    def _format_time(self, time_str):
        """Định dạng chuỗi thời gian để hiển thị"""
        if not time_str:
            return '--'
        try:
            if 'T' in time_str:
                return time_str.split('T')[1][:8]
            return time_str
        except:
            return '--'
    
    def _calculate_work_duration(self, check_in, check_out):
        """Tính thời gian làm việc"""
        if not check_in or not check_out:
            return "--"
        
        try:
            # Phân tích chuỗi đơn giản hóa
            in_str = check_in.split('T')[1][:8] if 'T' in check_in else check_in
            out_str = check_out.split('T')[1][:8] if 'T' in check_out else check_out
            
            in_time = datetime.strptime(in_str, "%H:%M:%S")
            out_time = datetime.strptime(out_str, "%H:%M:%S")
            duration = out_time - in_time
            
            hours = duration.seconds // 3600
            minutes = (duration.seconds % 3600) // 60
            return f"{hours}h {minutes}m"
        except:
            return "--"
    
    def _calculate_late_minutes(self, shift_start, check_in):
        """Tính số phút trễ"""
        if not shift_start or not check_in:
            return 0
        
        try:
            shift_time = datetime.strptime(shift_start, "%H:%M")
            in_str = check_in.split('T')[1][:5] if 'T' in check_in else check_in[:5]
            actual_in = datetime.strptime(in_str, "%H:%M")
            
            if actual_in > shift_time:
                return (actual_in - shift_time).seconds // 60
        except:
            pass
        return 0
    
    def _update_avatar(self, name):
        """Cập nhật avatar với chữ cái đầu và màu dựa trên tên"""
        initial = name[0].upper() if name else "?"
        # Tạo màu nhất quán từ tên
        name_hash = sum(ord(c) for c in name) % 6
        avatar_colors = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#06b6d4']
        avatar_color = avatar_colors[name_hash]
        
        self.avatar_label.config(text=initial, bg=avatar_color, fg="white")
    
    def _update_status_badge(self, status):
        """Cập nhật nhãn trạng thái với mã màu"""
        status_colors = {
            'ON_TIME': (self.colors['accent_green'], 'ĐÚNG GIỜ'),
            'LATE': (self.colors['accent_orange'], 'TRỄ'),
            'EARLY_LEAVE': (self.colors['accent_orange'], 'VỀ SỚM'),
            'LATE_EARLY_LEAVE': (self.colors['accent_red'], 'TRỄ & VỀ SỚM'),
            'FULL_TIME': (self.colors['accent_green'], 'ĐỦ GIỜ'),
            'HALF_DAY': (self.colors['accent_orange'], 'NỬA NGÀY'),
            'ABSENT': (self.colors['accent_red'], 'VẮNG MẶT'),
        }
        
        color, text = status_colors.get(status, (self.colors['bg_card_light'], status))
        self.user_status_badge.config(text=text, bg=color, fg="white")
    
    def _update_last_action(self, check_out, check_in_display, check_out_display, late_minutes):
        """Cập nhật hành động cuối với thông tin chi tiết hơn"""
        if check_out and check_out != '--':
            action_type = "Đã check-out"
            action_time = check_out_display
        else:
            action_type = "Đã check-in"
            action_time = check_in_display
        
        if late_minutes > 0:
            self.last_action_label.config(
                text=f"{action_type} lúc {action_time}\n(Trễ {late_minutes} phút)",
                fg=self.colors['accent_orange']
            )
        else:
            self.last_action_label.config(
                text=f"{action_type} lúc {action_time}",
                fg=self.colors['accent_green']
            )
