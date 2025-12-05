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
        self.create_section_header("📹 CAMERA", icon_color=self.colors['accent_blue'])
        
        camera_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        camera_frame.pack(fill=ctk.X, pady=(0, 15))
        
        # Start/Stop button
        self.start_btn = self.create_button(
            camera_frame,
            "▶️  Start Auto Check-in/out",
            self.main_app.start_attendance_mode,
            is_primary=True
        )
        self.start_btn.pack(fill=ctk.X, padx=15, pady=5)
        
        # Test camera button
        self.create_button(
            camera_frame,
            "🔍  Test Camera",
            self.main_app.test_camera,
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
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # ❌ ẨN: Request leave
        # self.create_button(
        #     emp_frame,
        #     "📋 Request Leave",
        #     self.main_app.request_leave,
        # ).pack(fill=ctk.X, padx=15, pady=5)
        
        # ❌ ẨN: My leave requests
        # self.create_button(
        #     emp_frame,
        #     "📄 My Leave Requests",
        #     self.main_app.view_my_leaves,
        # ).pack(fill=ctk.X, padx=15, pady=5)
        
        # ❌ ẨN: Create OT request
        # self.create_button(
        #     emp_frame,
        #     "🕒 Create OT Request",
        #     self.main_app.show_create_ot_dialog,
        # ).pack(fill=ctk.X, padx=15, pady=5)
        
        # ❌ ẨN: My OT requests
        # self.create_button(
        #     emp_frame,
        #     "🗂️ My OT Requests",
        #     self.main_app.show_my_ot_requests,
        # ).pack(fill=ctk.X, padx=15, pady=5)
        
        # ✅ GIỮ: View my salary
        self.create_button(
            emp_frame,
            "💰 View My Salary",
            self.main_app.view_my_salary,
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # ✅ GIỮ: Change password
        self.create_button(
            emp_frame,
            "🔐 Change My Password",
            self.main_app.employee_change_password,
        ).pack(fill=ctk.X, padx=15, pady=5)

    # ==================== ADMIN SECTION ====================
    
    def setup_admin_section(self):
        """Setup admin section with collapsible more options"""
        self.create_section_header("👑 ADMIN", icon_color=self.colors['accent_blue'])
        
        admin_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        admin_frame.pack(fill=ctk.X, pady=(0, 15))
        
        # Admin login
        self.create_button(
            admin_frame,
            "🔑 Admin Login",
            self.main_app.admin_login,
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Set shift time
        self.create_button(
            admin_frame,
            "⏰ Set Shift Time",
            self.main_app.set_shift_time,
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Register new user
        self.create_button(
            admin_frame,
            "➕ Register New User",
            self.main_app.register_new_user,
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # Register face
        self.create_button(
            admin_frame,
            "📸 Register Face",
            self.show_register_face_dialog,
        ).pack(fill=ctk.X, padx=15, pady=5)
        
        # More admin options (collapsible)
        self.more_admin_btn = self.create_button(
            admin_frame,
            "⚙️  More Admin Options ▼",
            self.toggle_more_admin,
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
            print("⚠️ User cancelled registration")
            return
        
        employee_code = employee_code.strip()
        
        if not employee_code:
            from tkinter import messagebox
            messagebox.showwarning("Warning", "Employee code cannot be empty!")
            return
        
        print(f"📝 Opening face registration for: {employee_code}")
        
        # ✅ VALIDATE EMPLOYEE EXISTS
        try:
            # Check if employee exists in system
            # (You may need to add an API endpoint to check this)
            pass
        except Exception as e:
            from tkinter import messagebox
            messagebox.showerror("Error", f"Failed to verify employee:\n{e}")
            return
        
        # Call register face with employee code
        self.main_app.register_face(employee_code)
    def setup_more_admin_options(self):
        """Setup additional admin options"""
        admin_options = [
            # ❌ ẨN: Manage Leaves
            # ("📋 Manage Leaves", self.main_app.manage_leaves),
            
            # ❌ ẨN: Manage All OT Requests
            # ("🕒 Manage All OT Requests", self.main_app.show_all_ot_requests),
            
            # ✅ GIỮ: Manage Payroll (hoặc ẩn nếu muốn)
            ("💼 Manage Payroll", self.main_app.manage_payroll),
            
            # ⚠️ TÙY CHỌN: Departments/Positions
            ("🏢 Manage Departments", self.main_app.manage_departments),
            ("👔 Manage Positions", self.main_app.manage_positions),
            
            # ✅ GIỮ: Core admin functions
            ("✏️ Manual Override Attendance", self.main_app.manual_override_attendance),
            ("🗑️ Delete Attendance Log", self.main_app.delete_attendance_log),
            ("🔄 Reset All Attendance", self.main_app.reset_all_attendance),
            ("🔐 Change Admin Password", self.main_app.admin_change_password),
        ]
        
        for text, command in admin_options:
            self.create_button(
                self.more_admin_frame,
                text,
                command,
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
        is_primary: bool = False,
    ) -> ctk.CTkButton:
        """Create a beautifully styled button with hover effects"""
        unified_color = self.colors.get('accent_blue', '#0ea5e9')
        
        if is_primary:
            # Primary button - solid color with shadow effect
            btn = ctk.CTkButton(
                parent,
                text=text,
                command=command,
                fg_color=unified_color,
                hover_color=self.darken_color(unified_color, 0.85),
                text_color="white",
                font=("Segoe UI", 12, "bold"),  # Increased from 11 to 12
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
                hover_color=self.lighten_color(unified_color, 0.1),
                text_color=unified_color,
                font=("Segoe UI", 11),  # Increased from 10 to 11
                corner_radius=8,
                height=38,
                border_width=1,
                border_color=unified_color,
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
