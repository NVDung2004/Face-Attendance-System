import tkinter as tk
import cv2
import time
import traceback
from threading import Thread
from tkinter import messagebox, simpledialog, font as tkfont
import ctypes

from ai_processor import AIProcessor
from api import APIClient
from .constants import AppColors, AppConfig
from .utils import UIHelpers, AudioManager
from .camera_core import CameraManager, FaceProcessor
from .components import HeaderComponent, LeftPanelComponent, CameraPanelComponent, UserInfoPanelComponent
from .dialogs import AuthDialogs, AdminDialogs, EmployeeDialogs, UserStatusDialog

class FaceAttendanceGUI:
    
    def __init__(self):
        # 1. Cấu hình Window
        self.root = tk.Tk()
        self._setup_dpi_awareness()
        
        self.scale_factor = self._get_scale_factor()
        print(f"[INIT] Scale Factor: {self.scale_factor:.2f}x")
        
        scaled_w = int(AppConfig.WINDOW_WIDTH * self.scale_factor)
        scaled_h = int(AppConfig.WINDOW_HEIGHT * self.scale_factor)
        
        self.root.title("Face Attendance System - Professional")
        self.root.geometry(f"{scaled_w}x{scaled_h}")
        self.root.minsize(int(AppConfig.MIN_WINDOW_WIDTH * self.scale_factor), 
                         int(AppConfig.MIN_WINDOW_HEIGHT * self.scale_factor))
        
        self.colors = AppColors.get_colors()
        self.root.configure(bg=self.colors['bg_dark'])
        self._apply_font_scaling()
        
        # 2. Biến trạng thái
        self.camera_loop_id = None 
        self.camera_loop_running = False
        self.attendance_start_time = 0
        self.current_mode = None
        self.admin_logged_in = False
        self.employee_logged_in = False
        
        # 3. Khởi tạo Modules
        print("[INIT] Loading Core Modules...")
        try:
            self.api_client = APIClient(base_url="http://localhost:8080/api")
            Thread(target=self.api_client.get_public_shift_time, daemon=True).start()
        except Exception as e:
            print(f"[WARN] API Init: {e}")
            self.api_client = APIClient()
        
        self.ai_processor = AIProcessor()
        self.audio_manager = AudioManager()
        self.camera_manager = CameraManager(self.colors)
        
        self.face_processor = FaceProcessor(
            self.ai_processor, 
            self.api_client, 
            self.audio_manager,
            self.colors
        )
        
        # 4. Dialogs
        self.auth_dialogs = AuthDialogs(self)
        self.admin_dialogs = AdminDialogs(self)
        self.employee_dialogs = EmployeeDialogs(self)
        self.UserStatusDialog = UserStatusDialog
        
        # 5. Dựng giao diện
        self.setup_ui()
        
        # 6. Auto Detect Camera
        self.camera_manager.selected_camera = 0 
        self.camera_manager.detect_cameras_async(self.header.mode_badge)
        
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        print("[INIT] GUI Ready!")
        
    def _setup_dpi_awareness(self):
        try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except: pass
    
    def _get_scale_factor(self):
        try:
            w = self.root.winfo_screenwidth()
            h = self.root.winfo_screenheight()
            return max(0.8, min(1.5, min(w/1920, h/1080)))
        except: return 1.0
    
    def _apply_font_scaling(self):
        try:
            s = int(9 * self.scale_factor)
            for f in ["TkDefaultFont", "TkTextFont", "TkFixedFont"]:
                tkfont.nametofont(f).configure(size=s)
        except: pass
            
    def scale(self, v):
        return int(v * self.scale_factor) if isinstance(v, (int, float)) else v
            
    def setup_ui(self):
        UIHelpers.setup_ttk_styles(self.colors)
        pad = self.scale(20)
        gap = self.scale(15)
        
        main = tk.Frame(self.root, bg=self.colors['bg_dark'])
        main.pack(fill=tk.BOTH, expand=True)
        
        # Header
        self.header = HeaderComponent(main, self.colors)
        try:
            self.header.set_main_app(self)
            self.header.set_api_client(self.api_client)
        except: pass
        
        # Body
        body = tk.Frame(main, bg=self.colors['bg_dark'])
        body.pack(fill=tk.BOTH, expand=True, padx=pad, pady=(0, pad))
        
        # Left
        left = tk.Frame(body, bg=self.colors['bg_card'], width=self.scale(300))
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, gap))
        left.pack_propagate(False)
        self.left_panel = LeftPanelComponent(left, self.colors, self)

        # Center (Camera)
        center = tk.Frame(body, bg=self.colors['bg_card'], width=self.scale(640))
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, gap))
        center.pack_propagate(False)
        self.camera_panel = CameraPanelComponent(center, self.colors)

        # Right (Info)
        right = tk.Frame(body, bg=self.colors['bg_card'], width=self.scale(300))
        right.pack(side=tk.LEFT, fill=tk.Y, padx=(0, gap))
        right.pack_propagate(False)
        self.user_info_panel = UserInfoPanelComponent(right, self.colors)
        
        self._setup_debug_menu()

    def _setup_debug_menu(self):
        menubar = tk.Menu(self.root)
        debug = tk.Menu(menubar, tearoff=0)
        self._relax_mask = tk.BooleanVar(value=False)
        debug.add_checkbutton(label="Relax Mask", variable=self._relax_mask, 
                              command=lambda: setattr(self.face_processor, 'relax_mask_blocking', self._relax_mask.get()))
        menubar.add_cascade(label="Debug", menu=debug)
        self.root.config(menu=menubar)

    # --- Auth ---
    def employee_login(self): self.auth_dialogs.employee_login()
    def admin_login(self): self.auth_dialogs.admin_login()
    def logout(self): self.auth_dialogs.logout()
    
    def update_login_status(self):
        if self.api_client.is_authenticated():
            is_admin = self.api_client.is_admin()
            self.admin_logged_in = is_admin
            self.employee_logged_in = not is_admin
            if hasattr(self, 'header'):
                self.header.update_login_status(is_admin, not is_admin, self.api_client)

    # --- Features ---
    def view_employee_ot_history(self):
        if not self.employee_logged_in: return
        from app.dialogs.employee_ot_history_dialog import show_employee_ot_history_dialog 
        show_employee_ot_history_dialog(self.root, self.api_client, self.colors)

    def request_employee_ot(self):
        if not self.employee_logged_in: return
        from app.dialogs.employee_ot_history_dialog import EmployeeOtRequestDialog
        EmployeeOtRequestDialog(self.root, self.api_client, self.colors)
            
    def view_my_profile(self):
        if self.api_client.is_authenticated():
            from app.dialogs.profile_dialog import show_profile_dialog
            show_profile_dialog(self.root, self.api_client, self.colors)
    
    def register_new_user(self): self.admin_dialogs.register_new_user()
    def set_shift_time(self): self.admin_dialogs.set_shift_time()
    def admin_change_password(self): self.admin_dialogs.admin_change_password()
    def employee_change_password(self): self.employee_dialogs.employee_change_password()

    def manual_override_attendance(self):
        if not self.admin_logged_in: return
        from .dialogs import ManualOverrideDialog
        ManualOverrideDialog(self.root, self.api_client, self.colors)
    
    def delete_attendance_log(self):
        if not self.admin_logged_in: return
        from .dialogs import DeleteLogDialog
        DeleteLogDialog(self.root, self.api_client, self.colors)
    
    def reset_all_attendance(self):
        if not self.admin_logged_in: return
        if messagebox.askyesno("Confirm", "Reset all today's data?"):
            if self.api_client.reset_all_today():
                messagebox.showinfo("Success", "Reset complete")
            else:
                messagebox.showerror("Error", "Reset failed")

    # --- Camera Logic ---
    def start_attendance_mode(self):
        if self.camera_manager.camera_running:
            self.stop_camera()
            return

        if self.camera_manager.selected_camera is None:
            self.camera_manager.selected_camera = 0

        self.current_mode = "attendance"
        self.attendance_start_time = time.time()
        
        print(f"[CAMERA] Starting index {self.camera_manager.selected_camera}")
        if self.camera_manager.start_camera():
            if hasattr(self.left_panel, 'start_btn'):
                self.left_panel.start_btn.configure(text="STOP ATTENDANCE")
            self.header.set_mode_active()
            self.camera_loop_running = True
            self.camera_loop()
        else:
            messagebox.showerror("Error", "Cannot start camera!")

    def test_camera(self):
        if self.camera_manager.camera_running:
            self.stop_camera()
            return
        self.current_mode = "test"
        if self.camera_manager.start_camera():
            self.header.set_mode_testing()
            self.camera_loop_running = True
            self.camera_loop()

    def camera_loop(self):
        if not self.camera_manager.camera_running or not self.camera_loop_running:
            return
        
        camera = self.camera_manager.camera
        if not camera: return
        
        try:
            ret, frame = camera.read()
            if not ret: 
                self.stop_camera()
                return
                
            frame = cv2.flip(frame, 1)
            current_time = time.time()
            fps = getattr(self.camera_manager, 'get_fps', lambda: 0)()
            
            processed_frame = frame.copy()
            
            if self.current_mode == "attendance":
                # Không truyền camera_panel để tránh conflict update
                processed_frame, result = self.face_processor.process_attendance_frame(
                    frame, fps, current_time
                )

                # --- LẤY DỮ LIỆU ĐỂ CẬP NHẬT UI ---
                tracker_info = {}
                if hasattr(self.face_processor, 'liveness_tracker'):
                    tracker_info = self.face_processor.liveness_tracker.get_debug_info()
                
                step = tracker_info.get("consecutive", 0)
                verified = tracker_info.get("ai_pass", False)
                sus = tracker_info.get("suspicion_score", 0)
                temporal_progress = tracker_info.get("temporal_progress", 0.0)
                temporal_frames = tracker_info.get("temporal_frames", 0)
                
                # Biến cờ để kiểm soát badge
                checkin_status = None
                user_name = ""
                
                if result:
                    checkin_status = "success"
                    user_name = result.get('fullName', 'Unknown')
                
                # Cập nhật Camera Panel (Thanh tiến trình & Badge)
                # Lưu ý: result=checkin_status chỉ truyền khi có sự thay đổi
                self.camera_panel.update_stats(
                    fps=fps,
                    step=step,
                    max_steps=4,
                    verified=verified,
                    sus=sus,
                    result=checkin_status,
                    user_name=user_name,
                    temporal_progress=temporal_progress,
                    temporal_frames=temporal_frames
                )
                
                if result:
                    self.user_info_panel.update_user_info(result)
                    self.header.update_checkin_status(success=True, employee_name=user_name)
                    
                    # === ĐÂY LÀ ĐOẠN RESET SAU 1.5 GIÂY ===
                    # Gọi hàm update_stats với result="reset" để ẩn badge
                    self.root.after(1500, lambda: self.camera_panel.update_stats(result="reset"))
                    # ========================================
                    
            elif self.current_mode == "test":
                processed_frame = self.face_processor.process_test_frame(frame, fps)
                self.camera_panel.update_stats(fps=fps)
            
            self.camera_panel.display_frame(processed_frame)
            
        except Exception:
            pass # Ignore frame errors
        
        if self.camera_manager.camera_running:
            self.camera_loop_id = self.root.after(10, self.camera_loop)
    
    def stop_camera(self):
        if self.camera_loop_id:
            try: self.root.after_cancel(self.camera_loop_id)
            except: pass
            self.camera_loop_id = None
        
        self.camera_loop_running = False
        self.camera_manager.stop_camera()
        
        #  CLEAR ALL CACHES WHEN CAMERA STOPS
        self.face_processor.cached_face_bbox = None
        self.face_processor.cached_face_roi = None
        self.face_processor.cache_valid_until = 0
        self.face_processor.last_face_center = None
        self.face_processor.consecutive_detections = 0
        self.face_processor.last_result = None
        self.face_processor.last_result_time = 0
        self.face_processor.security_lockout_until = 0
        self.face_processor.lockout_reason = ""
        self.face_processor.liveness_tracker.reset()
        self.face_processor.frame_counter = 0
        print("[CACHE]  All caches cleared when camera stopped!")
        
        # Reset UI badges
        self.header.set_mode_idle()
        
        if hasattr(self.left_panel, 'start_btn'):
            self.left_panel.start_btn.configure(text="START ATTENDANCE")
        
        if hasattr(self.camera_panel, 'reset_display'):
             self.camera_panel.reset_display()

        if hasattr(self.left_panel, 'start_btn'):
            self.left_panel.start_btn.configure(text="START ATTENDANCE")
            
        self.header.mode_badge.config(text="Idle", bg=self.colors['bg_card_light'], fg=self.colors['text_secondary'])
        print("[CAMERA] Stopped")
    
    def register_face(self, code=None):
        if not self.admin_logged_in:
            messagebox.showerror("Error", "Admin login required!")
            return
        if not code:
            code = simpledialog.askstring("Register", "Enter employee code:", parent=self.root)
        if code and code.strip():
            from app.dialogs import FaceRegistrationDialog
            FaceRegistrationDialog(self, code.strip())
            
    def review_ot_today(self):
        if not self.admin_logged_in: return
        from app.dialogs import show_review_ot_dialog
        show_review_ot_dialog(self.root, self.api_client, self.colors)
    
    def on_closing(self):
        if self.camera_manager.camera_running:
            self.stop_camera()
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        try:
            self.root.mainloop()
        except: traceback.print_exc()
        finally:
            if self.camera_manager.camera_running:
                self.stop_camera()

if __name__ == "__main__":
    app = FaceAttendanceGUI()
    app.run()