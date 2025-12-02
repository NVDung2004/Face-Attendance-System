"""Left control panel - Modern CustomTkinter version with professional UI"""

import customtkinter as ctk
from typing import Callable, Optional


class LeftPanelComponent:
    """Modern left sidebar with professional design, smooth animations, and clear organization"""

    def __init__(self, parent, colors, main_app):
        self.colors = colors
        self.main_app = main_app
        self.admin_expanded = False
        self.more_admin_frame = None
        self.setup_panel(parent)

    def setup_panel(self, parent):
        """Setup main scrollable panel"""
        self.main_frame = ctk.CTkScrollableFrame(
            parent,
            fg_color=self.colors.get('bg_card', '#1a1a1a'),
            corner_radius=0,
            width=320,
            scrollbar_button_color=self.colors.get('accent_blue', '#0ea5e9'),
            scrollbar_button_hover_color=self.colors.get('accent_blue', '#0ea5e9'),
        )
        self.main_frame.pack(fill=ctk.BOTH, side=ctk.LEFT, padx=(0, 0), pady=0)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # Setup sections
        self.setup_camera_section()
        self.setup_employee_section()
        self.setup_admin_section()

    # ==================== CAMERA SECTION ====================
    
    def setup_camera_section(self):
        """Setup camera control section"""
        self.create_section_header("📹 CAMERA", icon_color=self.colors['accent_cyan'])
        
        camera_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        camera_frame.pack(fill=ctk.X, pady=(0, 15))
        
        # Start/Stop button
        self.start_btn = self.create_button(
            camera_frame,
            "▶️  Start Auto Check-in/out",
            self.main_app.start_attendance_mode,
            self.colors['accent_green'],
            is_primary=True
        )
        self.start_btn.pack(fill=ctk.X, padx=15, pady=5)
        
        # Test camera button
        self.create_button(
            camera_frame,
            "🔍  Test Camera",
            self.main_app.test_camera,
            self.colors['accent_cyan']
        ).pack(fill=ctk.X, padx=15, pady=5)

    # ==================== EMPLOYEE SECTION ====================
    
    def setup_employee_section(self):
        """Setup employee section"""
        self.create_section_header("👤 EMPLOYEE", icon_color=self.colors['accent_blue'])
        
        emp_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        emp_frame.pack(fill=ctk.X, pady=(0, 15))
        
        # Employee login
        self.create_button(
            emp_frame,
            "🔑 Employee Login",
            self.main_app.employee_login,
            self.colors['accent_blue']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Request leave
        self.create_button(
            emp_frame,
            "📋 Request Leave",
            self.main_app.request_leave,
            self.colors['accent_orange']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # My leave requests
        self.create_button(
            emp_frame,
            "📄 My Leave Requests",
            self.main_app.view_my_leaves,
            self.colors['accent_orange']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Create OT request
        self.create_button(
            emp_frame,
            "🕒 Create OT Request",
            self.main_app.show_create_ot_dialog,
            self.colors['accent_orange']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # My OT requests
        self.create_button(
            emp_frame,
            "🗂️ My OT Requests",
            self.main_app.show_my_ot_requests,
            self.colors['accent_blue']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # View my salary
        self.create_button(
            emp_frame,
            "💰 View My Salary",
            self.main_app.view_my_salary,
            self.colors['accent_green']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Change password
        self.create_button(
            emp_frame,
            "🔐 Change My Password",
            self.main_app.employee_change_password,
            self.colors['accent_blue']
        ).pack(fill=ctk.X, padx=15, pady=5)

    # ==================== ADMIN SECTION ====================
    
    def setup_admin_section(self):
        """Setup admin section with collapsible more options"""
        self.create_section_header("👑 ADMIN", icon_color=self.colors['accent_purple'])
        
        admin_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        admin_frame.pack(fill=ctk.X, pady=(0, 15))
        
        # Admin login
        self.create_button(
            admin_frame,
            "🔑 Admin Login",
            self.main_app.admin_login,
            self.colors['accent_purple']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Set shift time
        self.create_button(
            admin_frame,
            "⏰ Set Shift Time",
            self.main_app.set_shift_time,
            self.colors['accent_cyan']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Register new user
        self.create_button(
            admin_frame,
            "➕ Register New User",
            self.main_app.register_new_user,
            self.colors['accent_green']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Register face
        # Trong method setup_admin_section():

        self.create_button(
            admin_frame,
            "📸 Register Face",
            self.show_register_face_dialog,  # ← Thay đổi command
            self.colors['accent_blue']
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # More admin options (collapsible)
        self.more_admin_btn = self.create_button(
            admin_frame,
            "⚙️  More Admin Options ▼",
            self.toggle_more_admin,
            self.colors.get('accent_gray', '#6b7280')
        )
        self.more_admin_btn.pack(fill=ctk.X, padx=15, pady=5)
        
        # Hidden frame for more options
        self.more_admin_frame = ctk.CTkFrame(admin_frame, fg_color="transparent")

    def toggle_more_admin(self):
        """Toggle more admin options visibility"""
        if self.admin_expanded:
            # Collapse
            self.more_admin_frame.pack_forget()
            self.more_admin_btn.configure(text="⚙️  More Admin Options ▼")
            self.admin_expanded = False
        else:
            # Expand
            self.more_admin_frame.pack(fill=ctk.X, padx=15, pady=(5, 0))
            self.more_admin_btn.configure(text="⚙️  More Admin Options ▲")
            self.admin_expanded = True
            
            # Setup more admin buttons if not already setup
            if not self.more_admin_frame.winfo_children():
                self.setup_more_admin_options()
    def show_register_face_dialog(self):
        """Show dialog to input employee code then register face"""
        from tkinter import simpledialog
        
        employee_code = simpledialog.askstring(
            "Employee Code",
            "Enter employee code to register face:",
            parent=self.main_app.root
        )
        
        if not employee_code:
            return
        
        employee_code = employee_code.strip()
        
        if not employee_code:
            from tkinter import messagebox
            messagebox.showwarning("Warning", "Employee code cannot be empty!")
            return
        
        # Call register face with employee code
        self.main_app.register_face(employee_code)
    def setup_more_admin_options(self):
        """Setup additional admin options"""
        admin_options = [
            ("📋 Manage Leaves", self.main_app.manage_leaves, self.colors['accent_orange']),
            ("🕒 Manage All OT Requests", self.main_app.show_all_ot_requests, self.colors['accent_blue']),
            ("💼 Manage Payroll", self.main_app.manage_payroll, self.colors['accent_green']),
            ("🏢 Manage Departments", self.main_app.manage_departments, self.colors['accent_cyan']),
            ("👔 Manage Positions", self.main_app.manage_positions, self.colors['accent_purple']),
            ("✏️ Manual Override Attendance", self.main_app.manual_override_attendance, self.colors['accent_orange']),
            ("🗑️ Delete Attendance Log", self.main_app.delete_attendance_log, self.colors['accent_red']),
            ("🔄 Reset All Attendance", self.main_app.reset_all_attendance, self.colors['accent_red']),
            ("🔐 Change Admin Password", self.main_app.admin_change_password, self.colors['accent_blue']),
        ]
        
        for text, command, color in admin_options:
            self.create_button(
                self.more_admin_frame,
                text,
                command,
                color
            ).pack(fill=ctk.X, pady=3)

    # ==================== UI HELPERS ====================
    
    def create_section_header(self, text: str, icon_color: str = None):
        """Create a beautiful section header with gradient effect"""
        # Container for header
        header_container = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent"
        )
        header_container.pack(fill=ctk.X, pady=(15, 10))
        
        # Divider line with gradient effect
        divider = ctk.CTkFrame(
            header_container,
            height=2,
            fg_color=icon_color or self.colors.get('border', '#333333')
        )
        divider.pack(fill=ctk.X, padx=15)
        
        # Header label with icon color
        header = ctk.CTkLabel(
            header_container,
            text=text,
            font=("Segoe UI", 13, "bold"),
            text_color=icon_color or self.colors.get('text_primary', '#ffffff'),
            anchor="w"
        )
        header.pack(fill=ctk.X, padx=15, pady=(8, 0))

    def create_button(
        self,
        parent,
        text: str,
        command: Callable,
        color: str,
        is_primary: bool = False,
    ) -> ctk.CTkButton:
        """Create a beautifully styled button with hover effects"""
        
        if is_primary:
            # Primary button - solid color with shadow effect
            btn = ctk.CTkButton(
                parent,
                text=text,
                command=command,
                fg_color=color,
                hover_color=self.darken_color(color, 0.85),
                text_color="white",
                font=("Segoe UI", 11, "bold"),
                corner_radius=8,
                height=42,
                border_width=0,
                cursor="hand2",
            )
        else:
            # Secondary button - modern outlined style with smooth transition
            btn = ctk.CTkButton(
                parent,
                text=text,
                command=command,
                fg_color="transparent",
                hover_color=self.lighten_color(color, 0.1),
                text_color=color,
                font=("Segoe UI", 10),
                corner_radius=8,
                height=38,
                border_width=1,
                border_color=color,
                cursor="hand2",
            )
        
        return btn

    def darken_color(self, hex_color: str, factor: float = 0.8) -> str:
        """Darken a hex color for hover effect"""
        try:
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            r = int(r * factor)
            g = int(g * factor)
            b = int(b * factor)
            return f'#{r:02x}{g:02x}{b:02x}'
        except:
            return hex_color
    
    def lighten_color(self, hex_color: str, alpha: float = 0.1) -> str:
        """Lighten a color by mixing with background for subtle hover effect"""
        try:
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            
            # Mix with dark background
            bg_r, bg_g, bg_b = 26, 26, 26
            r = int(r * alpha + bg_r * (1 - alpha))
            g = int(g * alpha + bg_g * (1 - alpha))
            b = int(b * alpha + bg_b * (1 - alpha))
            
            return f'#{r:02x}{g:02x}{b:02x}'
        except:
            return self.colors.get('bg_hover', '#2a2a2a')