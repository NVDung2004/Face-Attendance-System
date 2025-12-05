"""Main GUI class - orchestrates all components."""

import tkinter as tk
import cv2
import time
from threading import Thread
from tkinter import messagebox, simpledialog
# Core imports
from ai_processor import AIProcessor
from api import APIClient
# App modules
from .constants import AppColors, AppConfig
from .utils import UIHelpers, AudioManager
from .camera_core import CameraManager, FaceProcessor

# UI Components
from .components import HeaderComponent, LeftPanelComponent, CameraPanelComponent, UserInfoPanelComponent

# Dialogs
from .dialogs import AuthDialogs, AdminDialogs, EmployeeDialogs, LeaveDialogs, FaceRegistrationDialog, OtDialogs,DepartmentDialog

class FaceAttendanceGUI:
    """Main Face Attendance GUI application"""
    
    def __init__(self):
        # Initialize main window
        self.root = tk.Tk()
        self.root.title("Face Attendance System - Professional")
        self.root.geometry(f"{AppConfig.WINDOW_WIDTH}x{AppConfig.WINDOW_HEIGHT}")
        self.root.minsize(AppConfig.MIN_WINDOW_WIDTH, AppConfig.MIN_WINDOW_HEIGHT)
        
        # Get colors
        self.colors = AppColors.get_colors()
        self.root.configure(bg=self.colors['bg_dark'])
        
        # ============ INITIALIZE API CLIENT ============
        try:
            print("🔧 Initializing API Client...")
            self.api_client = APIClient(base_url="http://localhost:8080/api")
            
            # Test connection
            print("🔍 Testing API connection...")
            shift_data = self.api_client.get_public_shift_time()
            if shift_data:
                print(f"✓ API connected successfully")
                print(f"  Shift time: {shift_data.get('startTime')} - {shift_data.get('endTime')}")
            else:
                print("⚠ Warning: Could not connect to API, but app will continue")
        except Exception as e:
            print(f"⚠ Warning: API initialization failed: {e}")
            self.api_client = APIClient()
        
        # ============ INITIALIZE CORE SERVICES ============
        print("🤖 Initializing AI processor...")
        self.ai_processor = AIProcessor()
        
        print("🎵 Initializing audio manager...")
        self.audio_manager = AudioManager()
        
        print("📷 Initializing camera manager...")
        self.camera_manager = CameraManager(self.colors)
        
        print("🎭 Initializing face processor...")
        self.face_processor = FaceProcessor(
            self.ai_processor, 
            self.api_client, 
            self.audio_manager,
            self.colors
        )
        
        # ============ INITIALIZE DIALOG HANDLERS ============
        print("🔧 Initializing dialog handlers...")
        self.auth_dialogs = AuthDialogs(self)
        self.admin_dialogs = AdminDialogs(self)
        self.employee_dialogs = EmployeeDialogs(self)
        self.leave_dialogs = LeaveDialogs(self)
        self.ot_dialogs = OtDialogs(self)
        
        # ============ STATE MANAGEMENT ============
        self.admin_logged_in = False
        self.employee_logged_in = False
        self.current_mode = None
        
        # ============ BUILD UI ============
        self.setup_ui()
        
        # ============ INITIALIZE CAMERA DETECTION ============
        self.camera_manager.detect_cameras_async(self.header.mode_badge)
        
        # Force set camera 0 for iVCam
        self.camera_manager.selected_camera = 1
        
        # ============ BIND CLOSE EVENT ============
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        print("✅ GUI initialization complete!")
        
    def setup_ui(self):
        """Setup main UI components"""
        # Setup styles
        UIHelpers.setup_ttk_styles(self.colors)
        
        # Main container
        main_container = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header
        self.header = HeaderComponent(main_container, self.colors)
        self.header.set_api_client(self.api_client)
        
        # Content area
        content = tk.Frame(main_container, bg=self.colors['bg_dark'])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Left panel
        left_panel = tk.Frame(content, bg=self.colors['bg_card'], width=340)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        left_panel.pack_propagate(False)
        self.left_panel = LeftPanelComponent(left_panel, self.colors, self)
        
        # Center panel
        center_panel = tk.Frame(content, bg=self.colors['bg_card'])
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 15))
        self.camera_panel = CameraPanelComponent(center_panel, self.colors)
        
        # Right panel
        right_panel = tk.Frame(content, bg=self.colors['bg_card'], width=320)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y)
        right_panel.pack_propagate(False)
        self.user_info_panel = UserInfoPanelComponent(right_panel, self.colors)
    
    # ================== AUTHENTICATION METHODS ==================
    
    def employee_login(self):
        """Employee login"""
        self.auth_dialogs.employee_login()
    
    def admin_login(self):
        """Admin login"""
        self.auth_dialogs.admin_login()
    
    def logout(self):
        """Logout"""
        self.auth_dialogs.logout()
    
    def update_login_status(self):
        """Update login status in header"""
        if self.api_client.is_authenticated():
            # Set login flags
            if self.api_client.is_admin():
                self.admin_logged_in = True
            else:
                self.employee_logged_in = True
            
            # Update header if available
            if hasattr(self, 'header') and hasattr(self.header, 'update_login_info'):
                self.header.update_login_info(
                    self.api_client.full_name,
                    self.api_client.user_role
                )
    
    # ================== LEAVE METHODS ==================
    
    def request_leave(self):
        """Request leave"""
        self.employee_dialogs.request_leave()
    
    def view_my_leaves(self):
        """View my leave requests"""
        self.employee_dialogs.show_my_leaves_dialog()
    
    def manage_leaves(self):
        """Manage leaves (admin)"""
        self.leave_dialogs.manage_leaves()
    
    # ================== OT METHODS ==================
    
    def show_create_ot_dialog(self):
        """Employee: Create OT request"""
        self.ot_dialogs.show_create_ot_dialog()
    
    def show_my_ot_requests(self):
        """Employee: View my OT requests"""
        self.ot_dialogs.show_my_ot_requests()
    
    def show_all_ot_requests(self, status=None):
        """Admin: View all OT requests"""
        self.ot_dialogs.show_all_ot_requests(status)
    
    # ================== ADMIN METHODS ==================
    
    def register_new_user(self):
        """Admin: Register new user"""
        self.admin_dialogs.register_new_user()
    
    def set_shift_time(self):
        """Admin: Set shift time"""
        self.admin_dialogs.set_shift_time()
    
    def manual_override_attendance(self):
        """Admin: Manual override attendance"""
        if not self.admin_logged_in:
            tk.messagebox.showwarning("Access Denied", "Admin login required!")
            return
        from .dialogs import ManualOverrideDialog
        ManualOverrideDialog(self.root, self.api_client, self.colors)
    
    def delete_attendance_log(self):
        """Admin: Delete attendance log"""
        if not self.admin_logged_in:
            tk.messagebox.showwarning("Access Denied", "Admin login required!")
            return
        from .dialogs import DeleteLogDialog
        DeleteLogDialog(self.root, self.api_client, self.colors)
    
    def reset_all_attendance(self):
        """Admin: Reset all attendance"""
        if not self.admin_logged_in:
            tk.messagebox.showwarning("Access Denied", "Admin login required!")
            return
        if self.api_client.reset_all_today():
            tk.messagebox.showinfo("Success", "All attendance reset successfully!")
        else:
            tk.messagebox.showerror("Error", "Failed to reset attendance")
    
    def admin_change_password(self):
        """Admin: Change admin password"""
        self.admin_dialogs.admin_change_password()
    
    def employee_change_password(self):
        """Employee: Change own password"""
        self.employee_dialogs.employee_change_password()
    
    # ================== PAYROLL & MANAGEMENT ==================
    
    def view_my_salary(self):
        """View my salary - Employee feature"""
        if not self.api_client.is_authenticated():
            messagebox.showwarning("Warning", "Please login first!")
            return

        try:
            print("Fetching salary data...")
            
            # ✅ GỌI TRỰC TIẾP
            data = self.api_client.get_my_salary()
            
            if not data:
                messagebox.showinfo("No Data", "No salary data for this month yet.")
                return

            # ✅ FIX IMPORT PATH (salary_diaglog NOT salary_dialog)
            from app.dialogs.salary_diaglog import SalaryViewDialog
            SalaryViewDialog(self, data)

        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to load salary:\n{e}")
    
    def manage_payroll(self):
        """Admin: Manage payroll"""
        if not self.is_admin_logged_in():
            messagebox.showwarning("Warning", "Admin login required!")
            return
        
        try:
            from app.dialogs.admin_payroll_dialog import AdminPayrollDialog
            AdminPayrollDialog(self)
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Failed to open payroll management:\n{str(e)}")
    
    def manage_departments(self):
        try:
            from app.dialogs import DepartmentDialog  # ← import tuyệt đối, an toàn nhất
            DepartmentDialog(self)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể mở quản lý phòng ban:\n{e}")
    
    def manage_positions(self):
        """Admin: Manage positions"""
        from .dialogs import PositionDialog
        PositionDialog(self.root, self.api_client, self.colors)
    
    # ================== CAMERA OPERATIONS ==================
    
    def start_attendance_mode(self):
        """Start auto attendance mode"""
        if self.camera_manager.camera_running:
            self.stop_camera()
            if hasattr(self, 'left_panel') and hasattr(self.left_panel, 'start_btn'):
                self.left_panel.start_btn.configure(text="▶️  Start Auto Check-in/out")
            self.header.mode_badge.config(
                text="⏸️ Idle", 
                bg=self.colors['bg_card_light'],
                fg=self.colors['text_secondary']
            )
            return
            
        if self.camera_manager.selected_camera is None:
            tk.messagebox.showwarning("No Camera", "Please detect cameras first!")
            return
            
        self.current_mode = "attendance"
        
        # Start camera
        if not self.camera_manager.start_camera():
            tk.messagebox.showerror("Error", "Cannot start camera!")
            return
        
        if hasattr(self, 'left_panel') and hasattr(self.left_panel, 'start_btn'):
            self.left_panel.start_btn.configure(text="⏹️  Stop Check-in/out")
        
        self.header.mode_badge.config(
            text="▶️ ACTIVE", 
            bg=self.colors['accent_green'], 
            fg="white"
        )
        
        # Start camera loop
        self.camera_loop()
    
    def test_camera(self):
        """Test camera mode"""
        if self.camera_manager.camera_running:
            self.stop_camera()
            return
            
        if self.camera_manager.selected_camera is None:
            tk.messagebox.showwarning("No Camera", "Please detect cameras first!")
            return
            
        self.current_mode = "test"
        
        if not self.camera_manager.start_camera():
            tk.messagebox.showerror("Error", "Cannot start camera!")
            return
        
        self.header.mode_badge.config(
            text="🧪 Testing", 
            bg=self.colors['accent_cyan'], 
            fg="white"
        )
        
        self.camera_loop()
    
    def camera_loop(self):
        """Main camera processing loop"""
        if not self.camera_manager.camera_running:
            return
        
        camera = self.camera_manager.camera
        if camera is None:
            return
        
        frame_count = 0
        start_time = time.time()
        
        try:
            ret, frame = camera.read()
            if not ret:
                return
                
            frame = cv2.flip(frame, 1)
            frame_count += 1
            current_time = time.time()
            
            # Calculate FPS
            elapsed = current_time - start_time if start_time > 0 else 1
            fps = frame_count / elapsed if elapsed > 0 else 0
            
            # Process based on mode
            if self.current_mode == "attendance":
                frame, result = self.face_processor.process_attendance_frame(
                    frame, fps, current_time, self.camera_panel
                )
                
                # Update user info panel if recognition successful
                if result:
                    print(f"✅ Updating UI with result: {result.get('fullName', 'Unknown')}")
                    self.user_info_panel.update_user_info(result)
                    
            else:
                frame = self.face_processor.process_test_frame(frame, fps)
            
            # Display frame
            self.camera_panel.display_frame(frame)
            
        except Exception as e:
            print(f"Camera loop error: {e}")
        
        # Continue loop
        if self.camera_manager.camera_running:
            self.root.after(30, self.camera_loop)
    
    def stop_camera(self):
        """Stop camera"""
        self.camera_manager.stop_camera()
        self.camera_panel.reset_camera_display("📷 Camera stopped")
        self.header.mode_badge.config(
            text="⏸️ Idle", 
            bg=self.colors['bg_card_light'],
            fg=self.colors['text_secondary']
        )
    
   
       
        
    def is_admin_logged_in(self):
        
        # Check multiple token locations
        token = None
        
        # Location 1: self.token
        if hasattr(self, 'token') and self.token:
            token = self.token
            print(f"✓ Token found in: self.token")
            return True
        
        # Location 2: api_client.access_token (CORRECT!)
        if hasattr(self, 'api_client'):
            if hasattr(self.api_client, 'access_token') and self.api_client.access_token:
                token = self.api_client.access_token
                print(f"✓ Token found in: api_client.access_token")
                return True
            
            # Location 3: api_client.token (fallback)
            if hasattr(self.api_client, 'token') and self.api_client.token:
                token = self.api_client.token
                print(f"✓ Token found in: api_client.token")
                return True
        
        print(f"⚠️ No admin token found!")
        return False

    def register_face(self, employee_code=None):
        """Register face for employee (Admin only)"""
        try:
            # Check admin login
            if not self.is_admin_logged_in():
                tk.messagebox.showerror(
                    "Error",
                    "Admin login required!\n\nPlease login as admin first."
                )
                return
            
            # ✅ VALIDATE EMPLOYEE CODE
            if not employee_code:
                employee_code = tk.simpledialog.askstring(
                    "Employee Code",
                    "Enter employee code:",
                    parent=self.root
                )
            
            if not employee_code or not employee_code.strip():
                print("⚠️ Empty employee code - registration cancelled")
                return
            
            employee_code = employee_code.strip()
            
            print(f"📝 Opening face registration for: {employee_code}")
            
            # ✅ OPEN FACE REGISTRATION DIALOG
            from app.dialogs import FaceRegistrationDialog
            FaceRegistrationDialog(self, employee_code)
            
        except Exception as e:
            print(f"❌ Register face error: {e}")
            import traceback
            traceback.print_exc()
            tk.messagebox.showerror("Error", f"Failed to open registration: {e}")
    # ================== UTILITY METHODS ==================
    
    def on_closing(self):
        """Handle application closing"""
        if self.camera_manager.camera_running:
            self.stop_camera()
        
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Run the application"""
        try:
            print("\n" + "="*60)
            print("🚀 Face Attendance System Started")
            print("="*60)
            
            # Print API status
            if self.api_client.is_authenticated():
                self.api_client.print_status()
            
            # Start Tkinter main loop
            self.root.mainloop()
            
        except KeyboardInterrupt:
            print("\n⚠ Application interrupted by user")
        except Exception as e:
            print(f"\n❌ Application error: {e}")
        finally:
            # Cleanup
            if self.camera_manager.camera_running:
                self.stop_camera()
            
            print("\n👋 Face Attendance System closed")

# Entry point
def main():
    """Main function"""
    try:
        app = FaceAttendanceGUI()
        app.run()
    except Exception as e:
        print(f"Failed to start application: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()