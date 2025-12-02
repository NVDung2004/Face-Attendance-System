import cv2
import numpy as np
import time
import winsound
from datetime import datetime, date
from threading import Lock, Thread
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from PIL import Image, ImageTk, ImageDraw, ImageFont
import io
from ai_processor import AIProcessor
from api_client import APIClient


class FaceAttendanceGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Face Attendance System - Professional")
        self.root.geometry("1700x1000")
        self.root.configure(bg="#0f172a")
        self.root.minsize(1400, 800)
        
        # Color scheme - Modern dark theme
        self.colors = {
            'bg_dark': '#0f172a',
            'bg_card': '#1e293b',
            'bg_card_light': '#334155',
            'accent_blue': '#3b82f6',
            'accent_green': '#10b981',
            'accent_red': '#ef4444',
            'accent_orange': '#f59e0b',
            'accent_purple': '#8b5cf6',
            'accent_cyan': '#06b6d4',
            'accent_pink': '#ec4899',
            'text_primary': '#f8fafc',
            'text_secondary': '#94a3b8',
            'text_muted': '#64748b',
            'border': '#334155',
            'success': '#22c55e',
            'warning': '#eab308',
        }
        
        # Initialize components
        self.ai_processor = AIProcessor()
        self.api_client = APIClient()
        self.admin_logged_in = False
        self.employee_logged_in = False
        
        # Camera and processing
        self.camera = None
        self.camera_running = False
        self.selected_camera = None
        
        # Cooldown tracking
        self.last_successful_operation = {}
        self.cooldown_duration = 4
        self.face_detection_buffer = {}
        self.min_stable_detections = 5
        self.processing_lock = Lock()
        self.is_processing = False
        self.process_every_n_frames = 3
        self.frame_counter = 0
        self.use_beep = True
        
        # UI State
        self.current_mode = None
        self.last_result = None
        self.last_result_time = 0
        self.consecutive_detections = 0
        self.last_process_time = 0
        
        # User detail panel state
        self.current_user_info = None
        
        # Setup UI
        self.setup_styles()
        self.setup_ui()
        self.detect_cameras_async()
        
    def setup_styles(self):
        """Setup ttk styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Dark.TFrame', background=self.colors['bg_dark'])
        style.configure('Card.TFrame', background=self.colors['bg_card'])
        style.configure('CardLight.TFrame', background=self.colors['bg_card_light'])
        
    def create_rounded_rectangle(self, canvas, x1, y1, x2, y2, radius=20, **kwargs):
        """Draw a rounded rectangle on canvas"""
        points = [
            x1 + radius, y1, x1 + radius, y1,
            x2 - radius, y1, x2 - radius, y1,
            x2, y1, x2, y1 + radius,
            x2, y1 + radius, x2, y2 - radius,
            x2, y2 - radius, x2, y2,
            x2 - radius, y2, x2 - radius, y2,
            x1 + radius, y2, x1 + radius, y2,
            x1, y2, x1, y2 - radius,
            x1, y2 - radius, x1, y1 + radius,
            x1, y1 + radius, x1, y1
        ]
        return canvas.create_polygon(points, smooth=True, **kwargs)

    def create_logo(self, size=60):
        """Create modern logo"""
        logo_img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(logo_img)
        
        # Draw gradient-like circle
        draw.ellipse([0, 0, size-1, size-1], fill='#3b82f6')
        draw.ellipse([3, 3, size-4, size-4], fill='#1e293b')
        
        # Face icon
        center = size // 2
        face_size = size // 3
        draw.ellipse([center-face_size, center-face_size-5, 
                     center+face_size, center+face_size-5], 
                    outline='#3b82f6', width=2)
        
        # Eyes
        eye_y = center - 8
        draw.ellipse([center-10, eye_y, center-5, eye_y+5], fill='#3b82f6')
        draw.ellipse([center+5, eye_y, center+10, eye_y+5], fill='#3b82f6')
        
        # Smile
        draw.arc([center-8, center-2, center+8, center+10], 
                0, 180, fill='#3b82f6', width=2)
        
        return ImageTk.PhotoImage(logo_img)
        
    def setup_ui(self):
        """Setup main UI with modern glassmorphism design"""
        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header
        self.setup_header(main_container)
        
        # Content area
        content = tk.Frame(main_container, bg=self.colors['bg_dark'])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Left panel - Controls
        left_panel = tk.Frame(content, bg=self.colors['bg_card'], width=340)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left_panel.pack_propagate(False)
        
        self.setup_left_panel(left_panel)
        
        # Center panel - Camera
        center_panel = tk.Frame(content, bg=self.colors['bg_card'])
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        
        self.setup_camera_panel(center_panel)
        
        # Right panel - User Info (NEW!)
        right_panel = tk.Frame(content, bg=self.colors['bg_card'], width=320)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)
        
        self.setup_user_info_panel(right_panel)
        
    def setup_header(self, parent):
        """Setup modern header"""
        header = tk.Frame(parent, bg=self.colors['bg_card'], height=80)
        header.pack(fill=tk.X, padx=20, pady=20)
        header.pack_propagate(False)
        
        # Left - Logo and title
        left_header = tk.Frame(header, bg=self.colors['bg_card'])
        left_header.pack(side=tk.LEFT, fill=tk.Y, padx=20)
        
        self.logo = self.create_logo(50)
        logo_label = tk.Label(left_header, image=self.logo, bg=self.colors['bg_card'])
        logo_label.pack(side=tk.LEFT, padx=(0, 15))
        
        title_frame = tk.Frame(left_header, bg=self.colors['bg_card'])
        title_frame.pack(side=tk.LEFT, fill=tk.Y, pady=10)
        
        title = tk.Label(title_frame, text="FACE ATTENDANCE", 
                        font=("Segoe UI", 20, "bold"), 
                        bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        title.pack(anchor=tk.W)
        
        subtitle = tk.Label(title_frame, text="Smart Check-in System", 
                           font=("Segoe UI", 10), 
                           bg=self.colors['bg_card'], fg=self.colors['text_muted'])
        subtitle.pack(anchor=tk.W)
        
        # Right - Status badges
        right_header = tk.Frame(header, bg=self.colors['bg_card'])
        right_header.pack(side=tk.RIGHT, fill=tk.Y, padx=20, pady=15)
        
        # Camera status badge
        self.camera_badge = tk.Label(right_header, text="📷 Detecting...", 
                                    font=("Segoe UI", 9, "bold"),
                                    bg=self.colors['accent_orange'], fg="white",
                                    padx=12, pady=4)
        self.camera_badge.pack(side=tk.LEFT, padx=5)
        
        # Login status badge
        self.login_badge = tk.Label(right_header, text="👤 Not logged in", 
                                   font=("Segoe UI", 9, "bold"),
                                   bg=self.colors['bg_card_light'], fg=self.colors['text_secondary'],
                                   padx=12, pady=4)
        self.login_badge.pack(side=tk.LEFT, padx=5)
        
        # Mode status badge
        self.mode_badge = tk.Label(right_header, text="⏸️ Idle", 
                                  font=("Segoe UI", 9, "bold"),
                                  bg=self.colors['bg_card_light'], fg=self.colors['text_secondary'],
                                  padx=12, pady=4)
        self.mode_badge.pack(side=tk.LEFT, padx=5)
        
    def setup_left_panel(self, parent):
        """Setup left control panel"""
        # Scrollable frame container
        container = tk.Frame(parent, bg=self.colors['bg_card'])
        container.pack(fill=tk.BOTH, expand=True)

        # Canvas for scrolling
        canvas = tk.Canvas(container, bg=self.colors['bg_card'], highlightthickness=0)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        canvas.configure(yscrollcommand=scrollbar.set)

        # ------- FIX: tạo scrollable frame đúng cách -------
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg_card'])

        window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")

        # ------- Auto update scroll region -------
        def resize_scroll_region(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(window, width=canvas.winfo_width())

        scrollable_frame.bind("<Configure>", resize_scroll_region)

        # ------- FIX: Enable mouse scroll -------
        def _on_mouse_wheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind_all("<MouseWheel>", _on_mouse_wheel)

        # ------------- UI SECTIONS BELOW ---------------
        # Quick Actions Section
        self.create_section_header(scrollable_frame, "⚡ QUICK ACTIONS", self.colors['accent_blue'])

        actions_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        actions_frame.pack(fill=tk.X, padx=15, pady=(0, 20))

        self.start_btn = self.create_action_button(actions_frame, "▶️  Start Auto Check-in/out",
                                                self.start_attendance_mode, self.colors['accent_green'], True)
        self.create_action_button(actions_frame, "🧪  Test Camera",
                                self.test_camera, self.colors['accent_cyan'])
        self.create_action_button(actions_frame, "🔍  Detect Cameras",
                                self.detect_cameras_async, self.colors['accent_purple'])

        # Employee Section
        self.create_section_header(scrollable_frame, "👤 EMPLOYEE", self.colors['accent_blue'])

        emp_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        emp_frame.pack(fill=tk.X, padx=15, pady=(0, 20))

        self.create_action_button(emp_frame, "🔑  Employee Login",
                                self.employee_login, self.colors['accent_blue'])
        self.create_action_button(emp_frame, "📋  Request Leave",
                                self.request_leave, self.colors['accent_orange'])
        self.create_action_button(emp_frame, "🔐 Change My Password", 
                         self.employee_change_password, self.colors['accent_blue'])

        # Admin Section
        self.create_section_header(scrollable_frame, "🔐 ADMIN", self.colors['accent_red'])

        admin_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        admin_frame.pack(fill=tk.X, padx=15, pady=(0, 20))

        self.create_action_button(admin_frame, "🔐  Admin Login",
                                self.admin_login, self.colors['accent_red'])
        self.create_action_button(admin_frame, "📸  Register Face",
                                self.register_face, self.colors['accent_orange'])
        self.create_action_button(admin_frame, "⏰  Set Shift Time",
                                self.set_shift_time, self.colors['accent_purple'])
        self.create_action_button(admin_frame, "✅  Set Attendance (Single)",
                                self.set_attendance_single, self.colors['bg_card_light'])
        self.create_action_button(admin_frame, "📊  Set Attendance (Bulk)",
                                self.set_attendance_bulk, self.colors['bg_card_light'])
        self.create_action_button(admin_frame, "↩️  Reset Single Employee",
                                self.reset_single, self.colors['accent_pink'])
        self.create_action_button(admin_frame, "🔄  Reset All Today",
                                self.reset_all, self.colors['accent_red'])
        self.create_action_button(admin_frame, "📁  Manage Leaves",
                                self.manage_leaves, self.colors['accent_cyan'])
        self.create_action_button(admin_frame, "🔑 Reset Password", 
                             self.admin_reset_password, self.colors['accent_red'])
        self.create_action_button(admin_frame, "🔐 Change Password", 
                             self.admin_change_password, self.colors['accent_purple'])

        # Bottom actions
        bottom_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_card'])
        bottom_frame.pack(fill=tk.X, padx=15, pady=(10, 20))

        self.create_action_button(bottom_frame, "🚪  Logout",
                                self.logout, self.colors['bg_card_light'])
        self.create_action_button(bottom_frame, "❌  Exit Application",
                                self.exit_app, self.colors['accent_red'])

        
    def create_section_header(self, parent, text, accent_color):
        """Create section header with accent"""
        header_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        header_frame.pack(fill=tk.X, padx=15, pady=(15, 10))
        
        accent = tk.Frame(header_frame, bg=accent_color, width=4, height=20)
        accent.pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Label(header_frame, text=text, font=("Segoe UI", 10, "bold"),
                bg=self.colors['bg_card'], fg=self.colors['text_secondary']).pack(side=tk.LEFT)
        
    def create_action_button(self, parent, text, command, color, primary=False):
        """Create modern action button"""
        btn_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        btn_frame.pack(fill=tk.X, pady=3)
        
        if primary:
            btn = tk.Button(btn_frame, text=text, command=command,
                           bg=color, fg="white",
                           font=("Segoe UI", 10, "bold"),
                           relief=tk.FLAT, cursor="hand2",
                           padx=15, pady=12,
                           activebackground=self._adjust_brightness(color, 1.2),
                           activeforeground="white")
        else:
            btn = tk.Button(btn_frame, text=text, command=command,
                           bg=self.colors['bg_card_light'], fg=self.colors['text_primary'],
                           font=("Segoe UI", 9),
                           relief=tk.FLAT, cursor="hand2",
                           padx=15, pady=10,
                           activebackground=color,
                           activeforeground="white")
        
        btn.pack(fill=tk.X)
        
        # Hover effects
        def on_enter(e):
            btn.config(bg=color, fg="white")
        def on_leave(e):
            if primary:
                btn.config(bg=color, fg="white")
            else:
                btn.config(bg=self.colors['bg_card_light'], fg=self.colors['text_primary'])
        
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        
        return btn
    
    def _adjust_brightness(self, color, factor):
        """Adjust color brightness"""
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
        r = min(255, max(0, int(r * factor)))
        g = min(255, max(0, int(g * factor)))
        b = min(255, max(0, int(b * factor)))
        return f'#{r:02x}{g:02x}{b:02x}'
        
    def setup_camera_panel(self, parent):
        """Setup camera display panel"""
        # Header
        header = tk.Frame(parent, bg=self.colors['bg_card'])
        header.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(header, text="📹 LIVE CAMERA FEED", 
                font=("Segoe UI", 12, "bold"),
                bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(side=tk.LEFT)
        
        # Stats frame
        self.stats_frame = tk.Frame(header, bg=self.colors['bg_card'])
        self.stats_frame.pack(side=tk.RIGHT)
        
        self.fps_label = tk.Label(self.stats_frame, text="FPS: --", 
                                 font=("Segoe UI", 9),
                                 bg=self.colors['bg_card_light'], fg=self.colors['accent_green'],
                                 padx=8, pady=2)
        self.fps_label.pack(side=tk.LEFT, padx=3)
        
        self.detection_label = tk.Label(self.stats_frame, text="Detection: 0/5", 
                                       font=("Segoe UI", 9),
                                       bg=self.colors['bg_card_light'], fg=self.colors['accent_cyan'],
                                       padx=8, pady=2)
        self.detection_label.pack(side=tk.LEFT, padx=3)
        
        self.cooldown_label = tk.Label(self.stats_frame, text="Ready", 
                                      font=("Segoe UI", 9),
                                      bg=self.colors['accent_green'], fg="white",
                                      padx=8, pady=2)
        self.cooldown_label.pack(side=tk.LEFT, padx=3)
        
        # Camera canvas
        camera_container = tk.Frame(parent, bg=self.colors['bg_dark'], padx=3, pady=3)
        camera_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 15))
        
        self.camera_canvas = tk.Label(camera_container, 
                                     bg=self.colors['bg_dark'],
                                     text="📷 Camera not active\n\nClick 'Start Auto Check-in/out' or 'Test Camera' to begin",
                                     fg=self.colors['text_muted'],
                                     font=("Segoe UI", 14))
        self.camera_canvas.pack(fill=tk.BOTH, expand=True)
        
        # Tips section
        tips_frame = tk.Frame(parent, bg=self.colors['bg_card_light'])
        tips_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        tk.Label(tips_frame, text="💡 Tips: Good lighting • Face camera directly • Stay still 1-2 seconds • Remove glasses if needed",
                font=("Segoe UI", 9),
                bg=self.colors['bg_card_light'], fg=self.colors['text_secondary'],
                pady=8).pack()
        
    def setup_user_info_panel(self, parent):
        """Setup user info panel - Shows detailed info when face is recognized"""
        # Header
        header = tk.Frame(parent, bg=self.colors['bg_card'])
        header.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(header, text="👤 RECOGNIZED USER", 
                font=("Segoe UI", 11, "bold"),
                bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(anchor=tk.W)
        
        # User avatar placeholder
        self.avatar_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        self.avatar_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.avatar_label = tk.Label(self.avatar_frame, 
                                    text="👤",
                                    font=("Segoe UI", 48),
                                    bg=self.colors['bg_card_light'],
                                    fg=self.colors['text_muted'],
                                    width=6, height=2)
        self.avatar_label.pack(pady=10)
        
        # User name
        self.user_name_label = tk.Label(parent, text="Waiting for scan...",
                                       font=("Segoe UI", 16, "bold"),
                                       bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        self.user_name_label.pack(pady=(5, 0))
        
        # Status badge
        self.status_badge_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        self.status_badge_frame.pack(pady=10)
        
        self.user_status_badge = tk.Label(self.status_badge_frame, text="--",
                                         font=("Segoe UI", 10, "bold"),
                                         bg=self.colors['bg_card_light'],
                                         fg=self.colors['text_muted'],
                                         padx=15, pady=5)
        self.user_status_badge.pack()
        
        # Separator
        tk.Frame(parent, bg=self.colors['border'], height=1).pack(fill=tk.X, padx=15, pady=15)
        
        # Info cards
        self.info_container = tk.Frame(parent, bg=self.colors['bg_card'])
        self.info_container.pack(fill=tk.BOTH, expand=True, padx=15)
        
        # Create info cards
        self.info_cards = {}
        
        self.create_info_card("employee_code", "🆔 Employee Code", "--")
        self.create_info_card("department", "🏢 Department", "--")
        self.create_info_card("check_in", "🕐 Check-in Time", "--")
        self.create_info_card("check_out", "🕐 Check-out Time", "--")
        self.create_info_card("work_hours", "⏱️ Work Duration", "--")
        self.create_info_card("date", "📅 Date", "--")
        
        # Last action indicator
        self.last_action_frame = tk.Frame(parent, bg=self.colors['bg_card'])
        self.last_action_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.last_action_label = tk.Label(self.last_action_frame,
                                         text="",
                                         font=("Segoe UI", 9),
                                         bg=self.colors['bg_card'],
                                         fg=self.colors['text_muted'])
        self.last_action_label.pack()
        
    def create_info_card(self, key, label, value):
        """Create an info card"""
        card = tk.Frame(self.info_container, bg=self.colors['bg_card_light'])
        card.pack(fill=tk.X, pady=4)
        
        tk.Label(card, text=label, font=("Segoe UI", 9),
                bg=self.colors['bg_card_light'], fg=self.colors['text_muted']).pack(anchor=tk.W, padx=10, pady=(8, 0))
        
        value_label = tk.Label(card, text=value, font=("Segoe UI", 11, "bold"),
                              bg=self.colors['bg_card_light'], fg=self.colors['text_primary'])
        value_label.pack(anchor=tk.W, padx=10, pady=(0, 8))
        
        self.info_cards[key] = value_label
        
    def update_user_info_panel(self, result):
        """Update user info panel with recognition result"""
        if not result:
            return
            
        # Extract info from result
        name = result.get('fullName', 'Unknown')
        code = result.get('employeeCode', 'N/A')
        status = result.get('attendanceStatus', 'N/A')
        check_in = result.get('checkInTime', '')
        check_out = result.get('checkOutTime', '')
        department = result.get('department', result.get('position', 'N/A'))
        email = result.get('email', '')
        phone = result.get('phone', result.get('phoneNumber', ''))
        shift_start = result.get('shiftStart', result.get('startTime', ''))
        shift_end = result.get('shiftEnd', result.get('endTime', ''))
        
        # Format times
        if check_in and 'T' in check_in:
            check_in_display = check_in.split('T')[1][:8]
        else:
            check_in_display = check_in if check_in else '--'
            
        if check_out and 'T' in check_out:
            check_out_display = check_out.split('T')[1][:8]
        else:
            check_out_display = check_out if check_out else '--'
            
        # Calculate work duration
        work_duration = "--"
        if check_in and check_out:
            try:
                in_str = check_in.split('T')[1][:8] if 'T' in check_in else check_in
                out_str = check_out.split('T')[1][:8] if 'T' in check_out else check_out
                in_time = datetime.strptime(in_str, "%H:%M:%S")
                out_time = datetime.strptime(out_str, "%H:%M:%S")
                duration = out_time - in_time
                hours = duration.seconds // 3600
                minutes = (duration.seconds % 3600) // 60
                work_duration = f"{hours}h {minutes}m"
            except:
                pass
        
        late_minutes = 0
        early_leave_minutes = 0
        if shift_start and check_in:
            try:
                shift_time = datetime.strptime(shift_start, "%H:%M")
                in_str = check_in.split('T')[1][:5] if 'T' in check_in else check_in[:5]
                actual_in = datetime.strptime(in_str, "%H:%M")
                if actual_in > shift_time:
                    late_minutes = (actual_in - shift_time).seconds // 60
            except:
                pass
        
        # Update avatar with initial and random color based on name
        initial = name[0].upper() if name else "?"
        # Generate consistent color from name
        name_hash = sum(ord(c) for c in name) % len(['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#06b6d4'])
        avatar_colors = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899', '#06b6d4']
        avatar_color = avatar_colors[name_hash]
        
        self.avatar_label.config(text=initial,
                                bg=avatar_color,
                                fg="white")
        
        # Update name
        self.user_name_label.config(text=name)
        
        # Update status badge with color coding
        status_colors = {
            'ON_TIME': (self.colors['accent_green'], 'ON TIME'),
            'LATE': (self.colors['accent_orange'], 'LATE'),
            'EARLY_LEAVE': (self.colors['accent_orange'], 'EARLY LEAVE'),
            'LATE_EARLY_LEAVE': (self.colors['accent_red'], 'LATE & EARLY'),
            'FULL_TIME': (self.colors['accent_green'], 'FULL TIME'),
            'HALF_DAY': (self.colors['accent_orange'], 'HALF DAY'),
            'ABSENT': (self.colors['accent_red'], 'ABSENT'),
        }
        
        color, text = status_colors.get(status, (self.colors['bg_card_light'], status))
        self.user_status_badge.config(text=text, bg=color, fg="white")
        
        # Update info cards
        self.info_cards['employee_code'].config(text=code)
        self.info_cards['department'].config(text=department if department and department != 'N/A' else 'Not specified')
        self.info_cards['check_in'].config(text=check_in_display, 
                                          fg=self.colors['accent_orange'] if late_minutes > 0 else self.colors['text_primary'])
        self.info_cards['check_out'].config(text=check_out_display)
        self.info_cards['work_hours'].config(text=work_duration)
        self.info_cards['date'].config(text=str(date.today()))
        
        # Update last action with more detail
        if check_out and check_out != '--':
            action_type = "Checked out"
            action_time = check_out_display
        else:
            action_type = "Checked in"
            action_time = check_in_display
            
        current_time = datetime.now().strftime("%H:%M:%S")
        
        if late_minutes > 0:
            self.last_action_label.config(
                text=f"{action_type} at {action_time}\n(Late by {late_minutes} min)",
                fg=self.colors['accent_orange']
            )
        else:
            self.last_action_label.config(
                text=f"{action_type} at {action_time}",
                fg=self.colors['accent_green']
            )

    def reset_user_info_panel(self):
        """Reset user info panel to default state"""
        self.avatar_label.config(text="👤",
                                bg=self.colors['bg_card_light'],
                                fg=self.colors['text_muted'])
        self.user_name_label.config(text="Waiting for scan...")
        self.user_status_badge.config(text="--",
                                     bg=self.colors['bg_card_light'],
                                     fg=self.colors['text_muted'])
        
        for key in self.info_cards:
            self.info_cards[key].config(text="--")
            
        self.last_action_label.config(text="")
        
    def update_status(self, message):
        """Update status in header"""
        pass  # Status is shown in badges now
        
    def update_login_status(self):
        """Update login badge"""
        if self.admin_logged_in:
            self.login_badge.config(text="🔐 Admin", 
                                   bg=self.colors['accent_red'], fg="white")
        elif self.employee_logged_in:
            name = getattr(self.api_client, 'full_name', 'Employee')
            self.login_badge.config(text=f"👤 {name}", 
                                   bg=self.colors['accent_green'], fg="white")
        else:
            self.login_badge.config(text="👤 Not logged in", 
                                   bg=self.colors['bg_card_light'], 
                                   fg=self.colors['text_secondary'])
        
    def detect_cameras_async(self):
        """Enhanced camera detection with better status"""
        def detect():
            # ✅ Update status badge instead of camera_label
            self.mode_badge.config(text="🔍 Detecting...", bg=self.colors['accent_orange'])
            
            # Try camera 1 first
            cap = cv2.VideoCapture(1)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    self.selected_camera = 1
                    h, w = frame.shape[:2]
                    
                    # ✅ SỬA: Dùng mode_badge thay vì camera_label
                    self.mode_badge.config(text=f"📷 Camera 1 ({w}x{h})", 
                                        bg=self.colors['accent_green'], fg="white")
                    messagebox.showinfo("Camera", f"✅ Camera 1 detected ({w}x{h})")
                    cap.release()
                    return
                cap.release()
            
            # Fallback to other cameras
            self.mode_badge.config(text="🔍 Scanning...", bg=self.colors['accent_orange'])
            
            available_cameras = []
            for i in range(6):
                if i == 1:
                    continue
                cap = cv2.VideoCapture(i)
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret:
                        available_cameras.append((i, frame.shape))
                    cap.release()
            
            if available_cameras:
                cam_id, (h, w, _) = available_cameras[0]
                self.selected_camera = cam_id
                
                # ✅ Update badges
                self.mode_badge.config(text=f"📷 Camera {cam_id} ({w}x{h})", 
                                    bg=self.colors['accent_cyan'], fg="white")
                messagebox.showinfo("Camera", f"✅ Using backup Camera {cam_id} ({w}x{h})")
            else:
                self.selected_camera = None
                
                # ✅ Error state
                self.mode_badge.config(text="❌ No Camera", 
                                    bg=self.colors['accent_red'], fg="white")
                messagebox.showerror("Camera", "❌ No cameras detected!")
        
        import threading
        threading.Thread(target=detect, daemon=True).start()


        
    def start_attendance_mode(self):
        """Start auto attendance mode"""
        if self.camera_running:
            self.stop_camera()
            self.start_btn.config(text="▶️  Start Auto Check-in/out")
            self.mode_badge.config(text="⏸️ Idle", 
                                  bg=self.colors['bg_card_light'],
                                  fg=self.colors['text_secondary'])
            return
            
        if self.selected_camera is None:
            messagebox.showwarning("No Camera", "Please detect cameras first!")
            return
            
        self.current_mode = "attendance"
        self.camera_running = True
        self.start_btn.config(text="⏹️  Stop Check-in/out")
        self.mode_badge.config(text="▶️ ACTIVE", 
                              bg=self.colors['accent_green'], fg="white")
        Thread(target=self.camera_loop, daemon=True).start()
        
    def test_camera(self):
        """Test camera mode"""
        if self.camera_running:
            self.stop_camera()
            return
            
        if self.selected_camera is None:
            messagebox.showwarning("No Camera", "Please detect cameras first!")
            return
            
        self.current_mode = "test"
        self.camera_running = True
        self.mode_badge.config(text="🧪 Testing", 
                              bg=self.colors['accent_cyan'], fg="white")
        Thread(target=self.camera_loop, daemon=True).start()
        
    def stop_camera(self):
        """Stop camera"""
        self.camera_running = False
        if self.camera:
            self.camera.release()
            self.camera = None
        self.camera_canvas.config(image='', 
                                 text="📷 Camera stopped\n\nClick 'Start Auto Check-in/out' to resume")
        self.mode_badge.config(text="⏸️ Idle", 
                              bg=self.colors['bg_card_light'],
                              fg=self.colors['text_secondary'])
        
    def camera_loop(self):
        """Main camera processing loop"""
        self.camera = cv2.VideoCapture(self.selected_camera)
        if not self.camera.isOpened():
            self.camera_badge.config(text="📷 Error", bg=self.colors['accent_red'])
            return
            
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        self.camera.set(cv2.CAP_PROP_FPS, 30)
        
        frame_count = 0
        start_time = time.time()
        
        while self.camera_running:
            ret, frame = self.camera.read()
            if not ret:
                break
                
            frame = cv2.flip(frame, 1)
            frame_count += 1
            current_time = time.time()
            
            # Calculate FPS
            elapsed = current_time - start_time
            fps = frame_count / elapsed if elapsed > 0 else 0
            
            # Update FPS label
            self.fps_label.config(text=f"FPS: {fps:.1f}")
            
            # Process based on mode
            if self.current_mode == "attendance":
                frame = self.process_attendance_frame(frame, fps, current_time)
            else:
                frame = self.process_test_frame(frame, fps)
            
            # Display frame
            self.display_frame(frame)
            time.sleep(0.02)
            
        self.camera.release()
        self.camera = None
        
    def process_attendance_frame(self, frame, fps, current_time):
        """Process frame for attendance"""
        should_process = (self.frame_counter % self.process_every_n_frames == 0)
        self.frame_counter += 1
        
        if should_process:
            processed_faces = self.ai_processor.detect_face(frame)
            
            if len(processed_faces) > 0:
                self.consecutive_detections += 1
                time_since_last = current_time - self.last_process_time
                
                # Update detection label
                self.detection_label.config(
                    text=f"Detection: {self.consecutive_detections}/{self.min_stable_detections}",
                    bg=self.colors['accent_cyan'] if self.consecutive_detections < self.min_stable_detections else self.colors['accent_green']
                )
                
                if (self.consecutive_detections >= self.min_stable_detections and 
                    not self.is_processing and 
                    time_since_last >= self.cooldown_duration):
                    
                    result = self.process_face_auto(processed_faces[0])
                    self.last_process_time = current_time
                    
                    if result:
                        self.last_result = result
                        self.last_result_time = current_time
                        self.consecutive_detections = 0
                        self.play_beep_success()
                        self.update_user_info_panel(result)  # Update user panel!
                    else:
                        self.consecutive_detections = 0
                        self.play_beep_error()
            else:
                self.consecutive_detections = 0
                self.detection_label.config(
                    text="Detection: 0/5",
                    bg=self.colors['bg_card_light']
                )
        
        # Update cooldown label
        remaining = max(0, self.cooldown_duration - (current_time - self.last_process_time))
        if remaining > 0:
            self.cooldown_label.config(
                text=f"Wait: {remaining:.1f}s",
                bg=self.colors['accent_orange'], fg="white"
            )
        else:
            self.cooldown_label.config(
                text="Ready",
                bg=self.colors['accent_green'], fg="white"
            )
        
        # Draw UI on frame
        frame = self.draw_attendance_ui(frame, fps, current_time)
        return frame
        
    def process_test_frame(self, frame, fps):
        """Process frame for testing"""
        h, w = frame.shape[:2]
        
        # Draw overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (20, 20), (w-20, 80), (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        cv2.putText(frame, f"Camera Test Mode | FPS: {fps:.1f}", 
                   (40, 55), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 100), 2)
        
        return frame
        
    def draw_attendance_ui(self, frame, fps, current_time):
        """Draw UI elements on frame with modern styling"""
        h, w = frame.shape[:2]
        
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 40), (15, 23, 42), -1)
        cv2.addWeighted(overlay, 0.8, frame, 0.2, 0, frame)
        
        cv2.putText(frame, "AUTO CHECK-IN/OUT", 
                   (15, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (16, 185, 129), 1)
        
        progress_text = f"Detection: {self.consecutive_detections}/{self.min_stable_detections}"
        text_size = cv2.getTextSize(progress_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
        cv2.putText(frame, progress_text, 
                   (w - text_size[0] - 15, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (6, 182, 212), 1)
        
        remaining = max(0, self.cooldown_duration - (current_time - self.last_process_time))
        if remaining > 0:
            cooldown_color = (0, 165, 255)
            cv2.putText(frame, f"Wait: {remaining:.1f}s", 
                       (15, h - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.45, cooldown_color, 1)
        
        if self.last_result and (current_time - self.last_result_time) < 3:
            name = self.last_result.get('fullName', 'Unknown')
            status = self.last_result.get('attendanceStatus', 'N/A')
            
            # Smaller, elegant result box
            box_h = 60
            overlay = frame.copy()
            cv2.rectangle(overlay, (10, h - box_h - 10), (w - 10, h - 10), (16, 185, 129), -1)
            cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
            
            cv2.putText(frame, name, 
                       (25, h - box_h + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2)
            
            # Format status nicely
            status_display = status.replace('_', ' ').title()
            cv2.putText(frame, status_display, 
                       (25, h - box_h + 48), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (220, 255, 220), 1)
        
        return frame
        
    def process_face_auto(self, face_roi):
        """Process face for auto check-in/out"""
        if self.is_processing:
            return None
            
        with self.processing_lock:
            self.is_processing = True
            
        try:
            embedding = self.ai_processor.get_embedding(face_roi)
            if embedding is None:
                return None
                
            face_vector_b64 = self.ai_processor.encode_vector_to_base64(embedding)
            if face_vector_b64 is None:
                return None
                
            result = self.api_client.process_attendance(
                employee_code=None,
                face_vector_b64=face_vector_b64,
                operation_type="IN"
            )
            
            if result:
                employee_code = result.get('employeeCode')
                operation = result.get('attendanceStatus', 'UNKNOWN')
                current_time = time.time()
                
                if operation in ['ON_TIME', 'LATE', 'HALF_DAY', 'ABSENT']:
                    if employee_code in self.last_successful_operation:
                        last_op, last_time = self.last_successful_operation[employee_code]
                        time_since = current_time - last_time
                        
                        if time_since < self.cooldown_duration:
                            return None
                    
                    self.last_successful_operation[employee_code] = ('CHECK_IN', current_time)
                    return result
                    
                elif operation in ['EARLY_LEAVE', 'FULL_TIME', 'LATE_EARLY_LEAVE']:
                    self.last_successful_operation.pop(employee_code, None)
                    return result
                    
            return None
            
        except Exception as e:
            print(f"Error: {e}")
            return None
            
        finally:
            self.is_processing = False
            
    def display_frame(self, frame):
        """Display frame in GUI"""
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        
        # Get canvas size
        canvas_width = self.camera_canvas.winfo_width()
        canvas_height = self.camera_canvas.winfo_height()
        
        if canvas_width > 1 and canvas_height > 1:
            # Maintain aspect ratio
            img_ratio = img.width / img.height
            canvas_ratio = canvas_width / canvas_height
            
            if img_ratio > canvas_ratio:
                new_width = canvas_width
                new_height = int(canvas_width / img_ratio)
            else:
                new_height = canvas_height
                new_width = int(canvas_height * img_ratio)
                
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        photo = ImageTk.PhotoImage(image=img)
        
        self.camera_canvas.config(image=photo, text='')
        self.camera_canvas.image = photo
        
    def play_beep_success(self):
        """Play success beep"""
        if self.use_beep:
            try:
                winsound.Beep(1000, 200)
                time.sleep(0.1)
                winsound.Beep(1200, 200)
            except:
                pass
    
    def play_beep_error(self):
        """Play error beep"""
        if self.use_beep:
            try:
                winsound.Beep(400, 300)
            except:
                pass
        
    # ======================= DIALOGS =======================
    
    def create_modern_dialog(self, title, size="450x350", color=None):
        """Create a modern styled dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry(size)
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.grab_set()
        dialog.resizable(False, False)
        
        # Header
        header_color = color or self.colors['accent_blue']
        header = tk.Frame(dialog, bg=header_color, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text=title, font=("Segoe UI", 14, "bold"),
                bg=header_color, fg="white").pack(expand=True)
        
        # Content
        content = tk.Frame(dialog, bg=self.colors['bg_dark'])
        content.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)
        
        return dialog, content
    
    def create_input_field(self, parent, label, show=None):
        """Create a modern input field"""
        frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        frame.pack(fill=tk.X, pady=8)
        
        tk.Label(frame, text=label, font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_secondary']).pack(anchor=tk.W, pady=(0, 5))
        
        entry = tk.Entry(frame, font=("Segoe UI", 11),
                        bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                        insertbackground=self.colors['text_primary'],
                        relief=tk.FLAT, bd=0)
        if show:
            entry.config(show=show)
        entry.pack(fill=tk.X, ipady=10, ipadx=10)
        
        return entry
    
    def create_dialog_buttons(self, parent, confirm_text, confirm_cmd, confirm_color, cancel_cmd):
        """Create dialog action buttons"""
        btn_frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        
        confirm_btn = tk.Button(btn_frame, text=confirm_text, command=confirm_cmd,
                 bg=confirm_color, fg="white",
                 font=("Segoe UI", 10, "bold"),
                 relief=tk.FLAT, cursor="hand2",
                 padx=30, pady=10)
        confirm_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        tk.Button(btn_frame, text="Cancel", command=cancel_cmd,
                 bg=self.colors['bg_card_light'], fg=self.colors['text_primary'],
                 font=("Segoe UI", 10),
                 relief=tk.FLAT, cursor="hand2",
                 padx=30, pady=10).pack(side=tk.LEFT)
        
        return confirm_btn
        
    def employee_login(self):
        """Employee login dialog"""
        dialog, content = self.create_modern_dialog("Employee Login", "400x320", self.colors['accent_green'])
        
        code_entry = self.create_input_field(content, "Employee Code")
        code_entry.focus()
        pass_entry = self.create_input_field(content, "Password", show="•")
        
        def do_login(event=None):
            code = code_entry.get()
            password = pass_entry.get()
            
            if not code or not password:
                messagebox.showwarning("Input Error", "Please fill all fields!", parent=dialog)
                return
            
            if self.api_client.login_employee(code, password):
                self.employee_logged_in = True
                self.update_login_status()
                messagebox.showinfo("Success", f"Welcome, {self.api_client.full_name}!", parent=dialog)
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Login failed", parent=dialog)
        
        code_entry.bind('<Return>', lambda e: pass_entry.focus())
        pass_entry.bind('<Return>', do_login)
        dialog.bind('<Return>', do_login)
                
        self.create_dialog_buttons(content, "Login", do_login, self.colors['accent_green'], dialog.destroy)
        
    def admin_login(self):
        """Admin login dialog"""
        dialog, content = self.create_modern_dialog("Admin Login", "400x320", self.colors['accent_red'])
        
        id_entry = self.create_input_field(content, "Admin ID")
        id_entry.focus()
        pass_entry = self.create_input_field(content, "Password", show="•")
        
        def do_login(event=None):
            admin_id = id_entry.get()
            pwd = pass_entry.get()
            
            if not admin_id or not pwd:
                messagebox.showwarning("Input Error", "Please fill all fields!", parent=dialog)
                return
            
            if self.api_client.login_admin(admin_id, pwd):
                self.admin_logged_in = True
                self.update_login_status()
                messagebox.showinfo("Success", "Admin logged in successfully!", parent=dialog)
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Login failed", parent=dialog)
        
        id_entry.bind('<Return>', lambda e: pass_entry.focus())
        pass_entry.bind('<Return>', do_login)
        dialog.bind('<Return>', do_login)
                
        self.create_dialog_buttons(content, "Login", do_login, self.colors['accent_red'], dialog.destroy)
        
    def logout(self):
        """Logout"""
        if self.admin_logged_in or self.employee_logged_in or self.api_client.access_token:
            self.api_client.logout()
            self.admin_logged_in = False
            self.employee_logged_in = False
            self.update_login_status()
            self.reset_user_info_panel()
            messagebox.showinfo("Logout", "Logged out successfully")
        else:
            messagebox.showinfo("Info", "Not logged in")
    
    def register_face(self):
        """Register face - Admin only"""
        if not self.admin_logged_in:
            messagebox.showwarning("Access Denied", "Admin login required!")
            return
        
        emp_code = simpledialog.askstring("Register Face", "Enter Employee Code:")
        if not emp_code:
            return
        
        if self.camera_running:
            messagebox.showwarning("Camera Busy", "Please stop current camera operation first!")
            return
        
        if self.selected_camera is None:
            messagebox.showwarning("No Camera", "Please detect cameras first!")
            return
        
        # Create registration window
        reg_dialog = tk.Toplevel(self.root)
        reg_dialog.title(f"Register Face - {emp_code}")
        reg_dialog.geometry("950x750")
        reg_dialog.configure(bg=self.colors['bg_dark'])
        reg_dialog.grab_set()
        
        # Header
        header = tk.Frame(reg_dialog, bg=self.colors['accent_orange'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text=f"📸 Registering: {emp_code}", font=("Segoe UI", 14, "bold"),
                bg=self.colors['accent_orange'], fg="white").pack(expand=True)
        
        # Main content
        main_frame = tk.Frame(reg_dialog, bg=self.colors['bg_dark'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Instructions
        inst_frame = tk.Frame(main_frame, bg=self.colors['bg_card'])
        inst_frame.pack(fill=tk.X, pady=(0, 15))
        
        instructions_text = ("✓ Good lighting  •  ✓ Face camera directly  •  ✓ Remove glasses/mask  •  ✓ Stay still when capturing\n"
                            "Press SPACE to capture, ESC to cancel")
        
        tk.Label(inst_frame, text=instructions_text, font=("Segoe UI", 9),
                bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                pady=12).pack()
        
        # Camera display
        camera_frame = tk.Frame(main_frame, bg=self.colors['bg_dark'], padx=2, pady=2)
        camera_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        camera_label = tk.Label(camera_frame, bg=self.colors['bg_dark'])
        camera_label.pack(fill=tk.BOTH, expand=True)
        
        # Progress
        progress_var = tk.StringVar(value="Ready - Press SPACE to capture")
        progress_frame = tk.Frame(main_frame, bg=self.colors['accent_orange'])
        progress_frame.pack(fill=tk.X)
        
        progress_label = tk.Label(progress_frame, textvariable=progress_var,
                                 bg=self.colors['accent_orange'], fg="white",
                                 font=("Segoe UI", 11, "bold"), pady=10)
        progress_label.pack()
        
        # Registration state
        face_vectors = []
        capture_count = [0]
        total_photos = 5
        camera_active = [True]
        
        instructions = ["Look straight - Center", "Turn left 15°", 
                       "Turn right 15°", "Look straight again", "Slight smile"]
        
        def registration_loop():
            camera = cv2.VideoCapture(self.selected_camera)
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            def process_frame():
                if not camera_active[0]:
                    camera.release()
                    return
                
                ret, frame = camera.read()
                if not ret:
                    camera.release()
                    return
                
                frame = cv2.flip(frame, 1)
                processed_faces = self.ai_processor.detect_face(frame)
                
                # Quality check
                quality_ok = True
                quality_msg = "✅ Face Quality: OK"
                
                if len(processed_faces) > 0:
                    face = processed_faces[0]
                    if isinstance(face, np.ndarray):
                        h, w = face.shape[:2]
                        if h < 100 or w < 100:
                            quality_ok = False
                            quality_msg = "⚠️ Face too small! Move closer"
                        elif h > 400 or w > 400:
                            quality_ok = False
                            quality_msg = "⚠️ Face too large! Move back"
                        
                        gray = cv2.cvtColor(face, cv2.COLOR_BGR2GRAY)
                        brightness = np.mean(gray)
                        if brightness < 60:
                            quality_ok = False
                            quality_msg = "⚠️ Too dark! Need more light"
                        elif brightness > 200:
                            quality_ok = False
                            quality_msg = "⚠️ Too bright! Reduce light"
                
                # Draw modern UI
                h_frame, w_frame = frame.shape[:2]
                
                # Top bar
                overlay = frame.copy()
                cv2.rectangle(overlay, (0, 0), (w_frame, 70), (15, 23, 42), -1)
                cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
                
                cv2.putText(frame, f"Photo {capture_count[0] + 1}/{total_photos}", 
                           (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (16, 185, 129), 2)
                cv2.putText(frame, instructions[capture_count[0]], 
                           (20, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (148, 163, 184), 2)
                
                # Quality indicator
                if len(processed_faces) > 0:
                    color = (16, 185, 129) if quality_ok else (245, 158, 11)
                    cv2.putText(frame, quality_msg, (20, h_frame - 20), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                else:
                    cv2.putText(frame, "❌ No Face Detected", (20, h_frame - 20), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (239, 68, 68), 2)
                
                # Display
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame_rgb)
                img = img.resize((900, 520), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image=img)
                camera_label.config(image=photo)
                camera_label.image = photo
                
                camera_label.current_faces = processed_faces
                camera_label.quality_ok = quality_ok
                
                if camera_active[0]:
                    reg_dialog.after(30, process_frame)
            
            process_frame()
        
        def capture_photo():
            if capture_count[0] >= total_photos:
                return
            
            if not hasattr(camera_label, 'current_faces') or len(camera_label.current_faces) == 0:
                progress_var.set("❌ No face detected! Try again")
                progress_frame.config(bg=self.colors['accent_red'])
                return
            
            if not camera_label.quality_ok:
                progress_var.set("⚠️ Poor quality! Adjust and try again")
                progress_frame.config(bg=self.colors['accent_orange'])
                return
            
            progress_var.set(f"⏳ Capturing photo {capture_count[0] + 1}...")
            progress_frame.config(bg=self.colors['accent_cyan'])
            reg_dialog.update()
            
            embedding = self.ai_processor.get_embedding(camera_label.current_faces[0])
            if embedding is not None:
                face_vector = self.ai_processor.encode_vector_to_base64(embedding)
                face_vectors.append(face_vector)
                capture_count[0] += 1
                progress_var.set(f"✅ Photo {capture_count[0]}/{total_photos} captured!")
                progress_frame.config(bg=self.colors['accent_green'])
                self.play_beep_success()
                
                if capture_count[0] >= total_photos:
                    camera_active[0] = False
                    save_registration()
            else:
                progress_var.set("❌ Failed to process face! Try again")
                progress_frame.config(bg=self.colors['accent_red'])
        
        def save_registration():
            progress_var.set("💾 Saving to server...")
            progress_frame.config(bg=self.colors['accent_purple'])
            reg_dialog.update()
            
            if len(face_vectors) > 0:
                if self.api_client.register_face_vector(emp_code, face_vectors[0]):
                    messagebox.showinfo("Success", 
                                      f"✅ Employee {emp_code} registered successfully!\nTotal photos: {len(face_vectors)}")
                    reg_dialog.destroy()
                else:
                    messagebox.showerror("Error", "❌ Failed to register face")
                    camera_active[0] = False
                    reg_dialog.destroy()
            else:
                messagebox.showerror("Error", "❌ No photos captured")
                reg_dialog.destroy()
        
        def on_key(event):
            if event.keysym == 'space':
                capture_photo()
            elif event.keysym == 'Escape':
                camera_active[0] = False
                reg_dialog.destroy()
        
        reg_dialog.bind('<Key>', on_key)
        reg_dialog.protocol("WM_DELETE_WINDOW", lambda: [camera_active.__setitem__(0, False), reg_dialog.destroy()])
        
        registration_loop()
        
    def set_shift_time(self):
        """Set shift time - Admin only"""
        if not self.admin_logged_in:
            messagebox.showwarning("Access Denied", "Admin login required!")
            return
            
        dialog, content = self.create_modern_dialog("⏰ Set Shift Time", "400x320", self.colors['accent_purple'])
        
        start_entry = self.create_input_field(content, "Start Time (HH:MM)")
        start_entry.focus()
        end_entry = self.create_input_field(content, "End Time (HH:MM)")
        
        def do_set():
            start = start_entry.get()
            end = end_entry.get()
            
            if not start or not end:
                messagebox.showwarning("Input Error", "Please fill all fields!", parent=dialog)
                return
            
            if self.api_client.set_shift_time(start, end):
                messagebox.showinfo("Success", "✅ Shift time updated!", parent=dialog)
                dialog.destroy()
            else:
                messagebox.showerror("Error", "❌ Failed to update", parent=dialog)
                
        self.create_dialog_buttons(content, "Set", do_set, self.colors['accent_purple'], dialog.destroy)
        
    def set_attendance_single(self):
        """Admin: Set attendance for single employee with Enter key support"""
        if not self.check_admin_login():
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Set Attendance (Single)")
        dialog.geometry("500x400")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        title = tk.Label(dialog, text="📅 SET ATTENDANCE (SINGLE)", 
                        font=("Segoe UI", 16, "bold"),
                        bg=self.colors['bg_dark'], fg=self.colors['text_primary'])
        title.pack(pady=20)
        
        form_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form_frame.pack(pady=10, padx=40, fill='x')
        
        # Employee Code
        tk.Label(form_frame, text="Employee Code:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        emp_code_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35)
        emp_code_entry.pack(pady=(5, 15), fill='x')
        
        # Date
        tk.Label(form_frame, text="Date (YYYY-MM-DD) - Leave empty for today:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        date_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35)
        date_entry.pack(pady=(5, 15), fill='x')
        date_entry.insert(0, str(date.today()))
        
        # Check-in Time
        tk.Label(form_frame, text="Check-in Time (HH:MM):", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        checkin_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35)
        checkin_entry.pack(pady=(5, 15), fill='x')
        checkin_entry.insert(0, "08:00")
        
        # Check-out Time
        tk.Label(form_frame, text="Check-out Time (HH:MM) - Optional:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        checkout_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35)
        checkout_entry.pack(pady=(5, 15), fill='x')
        checkout_entry.insert(0, "17:00")
        
        # Info
        info_label = tk.Label(form_frame, text="ℹ️ Set manual attendance for employee",
                            font=("Segoe UI", 9, "italic"),
                            bg=self.colors['bg_dark'], fg=self.colors['accent_blue'])
        info_label.pack(pady=(0, 10))
        
        def do_set():
            emp_code = emp_code_entry.get().strip()
            date_input = date_entry.get().strip()
            checkin_time = checkin_entry.get().strip()
            checkout_time = checkout_entry.get().strip()
            
            if not emp_code:
                messagebox.showerror("Error", "Please enter employee code")
                return
            
            if not checkin_time:
                messagebox.showerror("Error", "Please enter check-in time")
                return
            
            # Validate time format
            try:
                if checkin_time:
                    datetime.strptime(checkin_time, "%H:%M")
                if checkout_time:
                    datetime.strptime(checkout_time, "%H:%M")
            except ValueError:
                messagebox.showerror("Error", "Invalid time format. Use HH:MM")
                return
            
            # Confirm
            summary = f"""Set attendance for:
    Employee: {emp_code}
    Date: {date_input or 'Today'}
    Check-in: {checkin_time}
    Check-out: {checkout_time or 'Not set'}

    Continue?"""
            
            if not messagebox.askyesno("Confirm", summary):
                return
            
            # Call API
            result = self.api_client.set_attendance_time(
                emp_code, 
                date_input or None, 
                checkin_time or None, 
                checkout_time or None
            )
            
            if result:
                messagebox.showinfo("Success", 
                                f"✅ Attendance set successfully!\n"
                                f"Employee: {emp_code}\n"
                                f"Status: {result.get('status')}\n"
                                f"Check-in: {result.get('checkInTime')}\n"
                                f"Check-out: {result.get('checkOutTime')}")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Failed to set attendance")
        
        # ✅ Enter key bindings
        emp_code_entry.bind('<Return>', lambda e: date_entry.focus())
        date_entry.bind('<Return>', lambda e: checkin_entry.focus())
        checkin_entry.bind('<Return>', lambda e: checkout_entry.focus())
        checkout_entry.bind('<Return>', lambda e: do_set())
        dialog.bind('<Return>', lambda e: do_set())
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        btn_frame.pack(pady=20)
        
        set_btn = tk.Button(btn_frame, text="📅 Set Attendance", command=do_set,
                        bg=self.colors['accent_purple'], fg="white",
                        font=("Segoe UI", 12, "bold"), padx=20, pady=8)
        set_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=dialog.destroy,
                            bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                            font=("Segoe UI", 12), padx=20, pady=8)
        cancel_btn.pack(side='left', padx=5)
        
        emp_code_entry.focus()
        
    def set_attendance_bulk(self):
        """Set attendance for all employees"""
        if not self.admin_logged_in:
            messagebox.showwarning("Access Denied", "Admin login required!")
            return
        
        dialog, content = self.create_modern_dialog("📊 Set Attendance (Bulk)", "450x380", self.colors['accent_pink'])
        
        date_entry = self.create_input_field(content, "Date (YYYY-MM-DD)")
        date_entry.insert(0, str(date.today()))
        date_entry.focus()
        
        in_entry = self.create_input_field(content, "Check-in (HH:MM)")
        out_entry = self.create_input_field(content, "Check-out (HH:MM)")
        
        def do_set():
            date_input = date_entry.get()
            in_time = in_entry.get()
            out_time = out_entry.get()
            
            response = self.api_client.set_attendance_time_bulk(date_input or None, in_time or None, out_time or None)
            
            if response:
                total = response.get('totalEmployees', 0)
                updated = response.get('successCount', 0)
                messagebox.showinfo("Success", f"✅ Updated {updated}/{total} employees!", parent=dialog)
                dialog.destroy()
            else:
                messagebox.showerror("Error", "❌ Failed to update", parent=dialog)
        
        self.create_dialog_buttons(content, "Set All", do_set, self.colors['accent_pink'], dialog.destroy)
        
    def reset_single(self):
        """Reset single employee attendance"""
        if not self.admin_logged_in:
            messagebox.showwarning("Access Denied", "Admin login required!")
            return
        
        emp_code = simpledialog.askstring("Reset Single", "Enter Employee Code to reset:")
        if emp_code:
            if self.api_client.reset_single_employee(emp_code):
                messagebox.showinfo("Success", f"✅ Reset attendance for {emp_code}!")
            else:
                messagebox.showerror("Error", "❌ Failed to reset")
                
    def reset_all(self):
        """Reset all employees attendance for today"""
        if not self.admin_logged_in:
            messagebox.showwarning("Access Denied", "Admin login required!")
            return
        
        confirm = messagebox.askyesno("Confirm Reset", "Reset ALL employee attendance for today?\n\nThis cannot be undone!")
        
        if confirm:
            if self.api_client.reset_all_today():
                messagebox.showinfo("Success", "✅ All attendance reset for today!")
            else:
                messagebox.showerror("Error", "❌ Failed to reset")
        
    def request_leave(self):
        """Request leave"""
        if not self.employee_logged_in and not self.api_client.access_token:
            messagebox.showwarning("Not Logged In", "Employee login required!")
            return
        
        dialog, content = self.create_modern_dialog("📋 Request Leave", "500x450", self.colors['accent_orange'])
        
        # Leave type
        tk.Label(content, text="Leave Type", font=("Segoe UI", 10),
                bg=self.colors['bg_dark'], fg=self.colors['text_secondary']).pack(anchor=tk.W, pady=(0, 5))
        
        leave_type_var = tk.StringVar(value="FULL_DAY")
        leave_frame = tk.Frame(content, bg=self.colors['bg_dark'])
        leave_frame.pack(fill=tk.X, pady=(0, 15))
        
        for text, value in [("Half Day", "HALF_DAY"), ("Full Day", "FULL_DAY"), ("Late Arrival", "LATE_ARRIVAL")]:
            tk.Radiobutton(leave_frame, text=text, variable=leave_type_var, 
                          value=value, bg=self.colors['bg_dark'], fg=self.colors['text_primary'],
                          selectcolor=self.colors['bg_card'],
                          activebackground=self.colors['bg_dark'],
                          font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=(0, 20))
        
        date_entry = self.create_input_field(content, "Date (YYYY-MM-DD)")
        date_entry.insert(0, str(date.today()))
        
        reason_entry = self.create_input_field(content, "Reason")
        
        def do_request():
            leave_type = leave_type_var.get()
            leave_date = date_entry.get()
            reason = reason_entry.get()
            
            if not reason:
                messagebox.showwarning("Input Error", "Please provide a reason!", parent=dialog)
                return
            
            result = self.api_client.request_leave(leave_date, leave_type, reason)
            
            if result:
                messagebox.showinfo("Success", "✅ Leave request submitted!", parent=dialog)
                dialog.destroy()
            else:
                messagebox.showerror("Error", "❌ Failed to submit", parent=dialog)
        
        self.create_dialog_buttons(content, "Submit", do_request, self.colors['accent_orange'], dialog.destroy)
        
    def manage_leaves(self):
        """Manage leaves - Admin only"""
        if not self.admin_logged_in:
            messagebox.showwarning("Access Denied", "Admin login required!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Manage Leaves")
        dialog.geometry("800x700")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.grab_set()
        
        # Header
        header = tk.Frame(dialog, bg=self.colors['accent_cyan'], height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="📁 Manage Leaves", font=("Segoe UI", 14, "bold"),
                bg=self.colors['accent_cyan'], fg="white").pack(expand=True)
        
        # Button frame
        button_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        button_frame.pack(fill=tk.X, padx=20, pady=20)
        
        buttons_data = [
            ("View Pending", lambda: self.view_pending_leaves(dialog), self.colors['accent_cyan']),
            ("Approve", lambda: self.approve_leave_dialog(dialog), self.colors['accent_green']),
            ("Reject", lambda: self.reject_leave_dialog(dialog), self.colors['accent_red']),
            ("By Employee", lambda: self.view_employee_leaves(dialog), self.colors['accent_purple']),
            ("By Date", lambda: self.view_leaves_by_date(dialog), self.colors['accent_orange']),
        ]
        
        for text, cmd, color in buttons_data:
            btn = tk.Button(button_frame, text=text, command=cmd,
                           bg=color, fg="white",
                           font=("Segoe UI", 9, "bold"),
                           relief=tk.FLAT, cursor="hand2",
                           padx=15, pady=8)
            btn.pack(side=tk.LEFT, padx=5)
        
        # Result frame
        result_frame = tk.Frame(dialog, bg=self.colors['bg_card'])
        result_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        scrollbar = ttk.Scrollbar(result_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.leave_result_text = tk.Text(result_frame, bg=self.colors['bg_card'], 
                                        fg=self.colors['text_primary'],
                                        font=("Consolas", 10),
                                        yscrollcommand=scrollbar.set,
                                        relief=tk.FLAT, padx=15, pady=15)
        self.leave_result_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.leave_result_text.yview)
        
        # Load pending by default
        self.view_pending_leaves(dialog)
    
    def view_pending_leaves(self, parent):
        """View pending leave requests"""
        leaves = self.api_client.get_pending_leaves()

        self.leave_result_text.delete("1.0", tk.END)

        if leaves:
            self.leave_result_text.insert(tk.END, "═" * 60 + "\n")
            self.leave_result_text.insert(tk.END, "  PENDING LEAVE REQUESTS\n")
            self.leave_result_text.insert(tk.END, "═" * 60 + "\n\n")

            for i, leave in enumerate(leaves, 1):
                full_name = leave.get('fullName') or "Unknown"
                department = leave.get('department') or "Unknown"
                leave_type = leave.get('leaveType') or "Unknown"
                leave_date = leave.get('leaveDate') or "Unknown"
                reason = leave.get('reason') or "None"

                self.leave_result_text.insert(tk.END, f"  #{i}  ID: {leave.get('id')}\n")
                self.leave_result_text.insert(tk.END, f"      Employee: {full_name} - {department}\n")
                self.leave_result_text.insert(tk.END, f"      Type: {leave_type}  |  Date: {leave_date}\n")
                self.leave_result_text.insert(tk.END, f"      Reason: {reason}\n")
                self.leave_result_text.insert(tk.END, "  " + "─" * 56 + "\n\n")

        else:
            self.leave_result_text.insert(tk.END, "\n  ℹ️ No pending requests found.\n")



    
    def approve_leave_dialog(self, parent):
        """Approve leave dialog"""
        leave_id = simpledialog.askinteger("Approve Leave", "Enter Leave ID:")
        if leave_id:
            note = simpledialog.askstring("Admin Note", "Admin note (optional):")
            
            if self.api_client.approve_leave(leave_id, note):
                messagebox.showinfo("Success", f"✅ Leave {leave_id} approved!")
                self.view_pending_leaves(parent)
            else:
                messagebox.showerror("Error", "❌ Failed to approve leave")
    
    def reject_leave_dialog(self, parent):
        """Reject leave dialog"""
        leave_id = simpledialog.askinteger("Reject Leave", "Enter Leave ID:")
        if leave_id:
            reason = simpledialog.askstring("Rejection Reason", "Reason (optional):")
            
            if self.api_client.reject_leave(leave_id, reason):
                messagebox.showinfo("Success", f"✅ Leave {leave_id} rejected!")
                self.view_pending_leaves(parent)
            else:
                messagebox.showerror("Error", "❌ Failed to reject leave")
    
    def view_employee_leaves(self, parent):
        """View employee leaves"""
        emp_code = simpledialog.askstring("Employee Leaves", "Enter Employee Code:")
        if emp_code:
            leaves = self.api_client.get_employee_leaves(emp_code)
            
            self.leave_result_text.delete("1.0", tk.END)
            
            if leaves:
                self.leave_result_text.insert(tk.END, "═" * 60 + "\n")
                self.leave_result_text.insert(tk.END, f"  LEAVES FOR {emp_code}\n")
                self.leave_result_text.insert(tk.END, "═" * 60 + "\n\n")
                
                for leave in leaves:
                    self.leave_result_text.insert(tk.END, f"  ID: {leave.get('id')}  |  {leave.get('leaveType')}\n")
                    self.leave_result_text.insert(tk.END, f"  Date: {leave.get('leaveDate')}  |  Status: {leave.get('status')}\n")
                    self.leave_result_text.insert(tk.END, f"  Reason: {leave.get('reason')}\n")
                    self.leave_result_text.insert(tk.END, "  " + "─" * 56 + "\n\n")
            else:
                self.leave_result_text.insert(tk.END, f"\n  ℹ️ No leaves found for {emp_code}.\n")
    
    def view_pending_leaves(self, parent):
        """View pending leave requests"""
        leaves = self.api_client.get_pending_leaves()
        
        # Xoá nội dung cũ
        self.leave_result_text.delete("1.0", tk.END)
        
        if leaves:
            self.leave_result_text.insert(tk.END, "═" * 60 + "\n")
            self.leave_result_text.insert(tk.END, "  PENDING LEAVE REQUESTS\n")
            self.leave_result_text.insert(tk.END, "═" * 60 + "\n\n")
            
            for i, leave in enumerate(leaves, 1):
                self.leave_result_text.insert(tk.END, f"  #{i}  ID: {leave.get('id')}\n")
                self.leave_result_text.insert(
                    tk.END, f"      Employee: {leave.get('fullName')} - {leave.get('department')}\n"
                )
                self.leave_result_text.insert(
                    tk.END, f"      Type: {leave.get('leaveType')}  |  Date: {leave.get('leaveDate')}\n"
                )
                self.leave_result_text.insert(tk.END, f"      Reason: {leave.get('reason')}\n")
                self.leave_result_text.insert(tk.END, "  " + "─" * 56 + "\n\n")
        else:
            self.leave_result_text.insert(tk.END, "\n  ℹ️ No pending requests found.\n")

        
    def exit_app(self):
        """Exit application"""
        if self.camera_running:
            self.stop_camera()
        self.root.quit()
        self.root.destroy()
        
    def run(self):
        """Run the application"""
        self.root.mainloop()

        # ============ PASSWORD MANAGEMENT ============
    
    def admin_reset_password(self):
        """Admin: Reset employee password with Enter key support"""
        if not self.check_admin_login():
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Reset Password")
        dialog.geometry("450x300")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Title
        title = tk.Label(dialog, text="🔑 ADMIN - RESET PASSWORD", 
                        font=("Segoe UI", 16, "bold"),
                        bg=self.colors['bg_dark'], fg=self.colors['text_primary'])
        title.pack(pady=20)
        
        # Form
        form_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form_frame.pack(pady=10, padx=40, fill='x')
        
        tk.Label(form_frame, text="Employee Code:", 
                 bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        emp_code_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35)
        emp_code_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="New Password:", 
                 bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        new_pwd_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35, show="*")
        new_pwd_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="Confirm Password:", 
                 bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        confirm_pwd_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35, show="*")
        confirm_pwd_entry.pack(pady=(5, 15), fill='x')
        
        # Info
        info_label = tk.Label(form_frame, text="⚠️ Admin can reset any employee password",
                             font=("Segoe UI", 9, "italic"),
                             bg=self.colors['bg_dark'], fg=self.colors['accent_orange'])
        info_label.pack(pady=(0, 10))
        
        def do_reset():
            code = emp_code_entry.get().strip()
            new_pwd = new_pwd_entry.get().strip()
            confirm_pwd = confirm_pwd_entry.get().strip()
            
            if not code or not new_pwd:
                messagebox.showerror("Error", "Please fill all fields")
                return
            
            if len(new_pwd) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters")
                return
            
            if new_pwd != confirm_pwd:
                messagebox.showerror("Error", "Passwords do not match")
                return
            
            if self.api_client.reset_password(code, new_pwd):
                messagebox.showinfo("Success", f"Password reset successfully for {code}")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Reset failed - check employee code")
        
        # Enter key bindings
        emp_code_entry.bind('<Return>', lambda e: new_pwd_entry.focus())
        new_pwd_entry.bind('<Return>', lambda e: confirm_pwd_entry.focus())
        confirm_pwd_entry.bind('<Return>', lambda e: do_reset())
        dialog.bind('<Return>', lambda e: do_reset())
        
        # Buttons
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        btn_frame.pack(pady=20)
        
        reset_btn = tk.Button(btn_frame, text="🔑 Reset Password", command=do_reset,
                             bg=self.colors['accent_red'], fg="white",
                             font=("Segoe UI", 12, "bold"), padx=20, pady=8)
        reset_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=dialog.destroy,
                              bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                              font=("Segoe UI", 12), padx=20, pady=8)
        cancel_btn.pack(side='left', padx=5)
        
        emp_code_entry.focus()
    def check_admin_login(self):
        """Check if admin is logged in"""
        if not self.admin_logged_in:
            messagebox.showwarning("Admin Required", "Please login as admin first")
            return False
        return True
    
    def admin_change_password(self):  # ✅ SỬA: Về đúng level với check_admin_login
        """Admin: Change employee password with Enter key support"""
        if not self.check_admin_login():
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Change Password")
        dialog.geometry("450x350")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        title = tk.Label(dialog, text="🔐 ADMIN - CHANGE PASSWORD", 
                        font=("Segoe UI", 16, "bold"),
                        bg=self.colors['bg_dark'], fg=self.colors['text_primary'])
        title.pack(pady=20)
        
        form_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form_frame.pack(pady=10, padx=40, fill='x')
        
        tk.Label(form_frame, text="Employee Code:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        emp_code_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35)
        emp_code_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="Current Password:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        old_pwd_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35, show="*")
        old_pwd_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="New Password:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        new_pwd_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35, show="*")
        new_pwd_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="Confirm New Password:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        confirm_pwd_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=35, show="*")
        confirm_pwd_entry.pack(pady=(5, 15), fill='x')
        
        info_label = tk.Label(form_frame, text="ℹ️ Requires current password for verification",
                            font=("Segoe UI", 9, "italic"),
                            bg=self.colors['bg_dark'], fg=self.colors['accent_blue'])
        info_label.pack(pady=(0, 10))
        
        def do_change():
            code = emp_code_entry.get().strip()
            old_pwd = old_pwd_entry.get().strip()
            new_pwd = new_pwd_entry.get().strip()
            confirm_pwd = confirm_pwd_entry.get().strip()
            
            if not code or not old_pwd or not new_pwd:
                messagebox.showerror("Error", "Please fill all fields")
                return
            
            if len(new_pwd) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters")
                return
            
            if new_pwd != confirm_pwd:
                messagebox.showerror("Error", "New passwords do not match")
                return
            
            if old_pwd == new_pwd:
                messagebox.showerror("Error", "New password must be different from current")
                return
            
            if self.api_client.change_password(code, old_pwd, new_pwd):
                messagebox.showinfo("Success", f"Password changed successfully for {code}")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Change failed - check current password")
        
        # Enter key bindings
        emp_code_entry.bind('<Return>', lambda e: old_pwd_entry.focus())
        old_pwd_entry.bind('<Return>', lambda e: new_pwd_entry.focus())
        new_pwd_entry.bind('<Return>', lambda e: confirm_pwd_entry.focus())
        confirm_pwd_entry.bind('<Return>', lambda e: do_change())
        dialog.bind('<Return>', lambda e: do_change())
        
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        btn_frame.pack(pady=20)
        
        change_btn = tk.Button(btn_frame, text="🔐 Change Password", command=do_change,
                            bg=self.colors['accent_purple'], fg="white",
                            font=("Segoe UI", 12, "bold"), padx=20, pady=8)
        change_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=dialog.destroy,
                            bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                            font=("Segoe UI", 12), padx=20, pady=8)
        cancel_btn.pack(side='left', padx=5)
        
        emp_code_entry.focus()
    def view_my_leaves(self):
        """View my leave requests (employee)"""
        leaves = self.main_app.api_client.get_my_leaves()
        self.leave_result_text.delete("1.0", "end")
        if leaves:
            self.leave_result_text.insert("end", "═" * 60 + "\n")
            self.leave_result_text.insert("end", "  MY LEAVE REQUESTS\n")
            self.leave_result_text.insert("end", "═" * 60 + "\n\n")
            for i, leave in enumerate(leaves, 1):
                self.leave_result_text.insert("end", f"  #{i}  ID: {leave.get('id')}\n")
                self.leave_result_text.insert(
                    "end",
                    f"      Type: {leave.get('leaveType')}  |  Date: {leave.get('leaveDate')}\n"
                )
                self.leave_result_text.insert(
                    "end",
                    f"      Status: {leave.get('status')}  |  Reason: {leave.get('reason')}\n"
                )
                self.leave_result_text.insert("end", "  " + "─" * 56 + "\n\n")
        else:
            self.leave_result_text.insert("end", "\n  ℹ️ No leave requests found.\n")
        
    def employee_change_password(self):
        """Employee: Change own password with Enter key support"""
        if not self.employee_logged_in:
            messagebox.showwarning("Login Required", "Please login as employee first")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Change My Password")
        dialog.geometry("400x300")
        dialog.configure(bg=self.colors['bg_dark'])
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        title = tk.Label(dialog, text="🔐 CHANGE MY PASSWORD", 
                        font=("Segoe UI", 16, "bold"),
                        bg=self.colors['bg_dark'], fg=self.colors['text_primary'])
        title.pack(pady=20)
        
        # Employee info
        emp_info = tk.Label(dialog, 
        text=f"Employee: {getattr(self.api_client, 'employee_code', 'N/A')} - {getattr(self.api_client, 'full_name', 'Unknown')}",
        font=("Segoe UI", 11),
        bg=self.colors['bg_dark'], fg=self.colors['accent_green'])
        emp_info.pack(pady=(0, 20))
        
        form_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        form_frame.pack(pady=10, padx=40, fill='x')
        
        tk.Label(form_frame, text="Current Password:", 
            bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        old_pwd_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=30, show="*")
        old_pwd_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="New Password:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        new_pwd_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=30, show="*")
        new_pwd_entry.pack(pady=(5, 15), fill='x')
        
        tk.Label(form_frame, text="Confirm New Password:", 
                bg=self.colors['bg_dark'], fg=self.colors['text_primary']).pack(anchor='w')
        confirm_pwd_entry = tk.Entry(form_frame, font=("Segoe UI", 12), width=30, show="*")
        confirm_pwd_entry.pack(pady=(5, 15), fill='x')
        
        def do_change():
            old_pwd = old_pwd_entry.get().strip()
            new_pwd = new_pwd_entry.get().strip()
            confirm_pwd = confirm_pwd_entry.get().strip()
            
            if not old_pwd or not new_pwd:
                messagebox.showerror("Error", "Please fill all fields")
                return
            
            if len(new_pwd) < 6:
                messagebox.showerror("Error", "Password must be at least 6 characters")
                return
            
            if new_pwd != confirm_pwd:
                messagebox.showerror("Error", "New passwords do not match")
                return
            
            if old_pwd == new_pwd:
                messagebox.showerror("Error", "New password must be different from current")
                return
            
            emp_code = getattr(self.api_client, 'employee_code', '')
            if self.api_client.change_password(emp_code, old_pwd, new_pwd):
                messagebox.showinfo("Success", "Your password has been changed successfully")
                dialog.destroy()
            else:
                messagebox.showerror("Error", "Change failed - check current password")
        
        # Enter key bindings
        old_pwd_entry.bind('<Return>', lambda e: new_pwd_entry.focus())
        new_pwd_entry.bind('<Return>', lambda e: confirm_pwd_entry.focus())
        confirm_pwd_entry.bind('<Return>', lambda e: do_change())
        dialog.bind('<Return>', lambda e: do_change())
        
        btn_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
        btn_frame.pack(pady=20)
        
        change_btn = tk.Button(btn_frame, text="🔐 Change Password", command=do_change,
                              bg=self.colors['accent_blue'], fg="white",
                              font=("Segoe UI", 12, "bold"), padx=20, pady=8)
        change_btn.pack(side='left', padx=5)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=dialog.destroy,
                              bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                              font=("Segoe UI", 12), padx=20, pady=8)
        cancel_btn.pack(side='left', padx=5)
        
        old_pwd_entry.focus()

if __name__ == "__main__":
    app = FaceAttendanceGUI()
    app.run()
