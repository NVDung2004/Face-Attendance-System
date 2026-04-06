"""Face registration dialog with 3-angle capture - OPTIMIZED VERSION
Giữ nguyên UI đẹp + Tối ưu performance + Code gọn hơn
"""

import tkinter as tk
from tkinter import messagebox
import cv2
from PIL import Image, ImageTk
import numpy as np
import threading
import os
import tempfile

# Liveness detection import
from ..camera_core import CameraManager
# TTS imports
try:
    import pyttsx3
    USE_PYTTSX3 = True
except:
    USE_PYTTSX3 = False

try:
    from gtts import gTTS
    import pygame
    USE_GTTS = True
except:
    USE_GTTS = False


class FaceRegistrationDialog:
    def _check_image_quality(self, frame, face_img, face_area_ratio=None):
        """Check ảnh quality: brightness, blur, size - CRITICAL for registration"""
        try:
            gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
            brightness = np.mean(gray)
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            h, w = frame.shape[:2]
            # Use provided face_area_ratio (from bbox on frame), fallback to old method if not provided
            if face_area_ratio is None:
                face_area_ratio = (face_img.shape[0] * face_img.shape[1]) / (w * h)
            quality_score = 0
            issues = []
            # Brightness check
            if 80 <= brightness <= 180:
                quality_score += 35
            elif 60 <= brightness <= 200:
                quality_score += 20
                issues.append("Lighting suboptimal")
            else:
                issues.append("Poor lighting")
            # Blur check (threshold: 100 for registration)
            if laplacian_var > 150:
                quality_score += 35
            elif laplacian_var > 100:
                quality_score += 20
                issues.append("Slight blur")
            else:
                issues.append("Too blurry")
            # Size check
            if face_area_ratio > 0.15:
                quality_score += 30
            elif face_area_ratio > 0.10:
                quality_score += 15
                issues.append("Move closer")
            else:
                issues.append("Face too small")
            return quality_score, issues, {
                'brightness': brightness,
                'sharpness': laplacian_var,
                'face_size_ratio': face_area_ratio
            }
        except Exception as e:
            print(f"Quality check error: {e}")
            return 0, ["Check failed"], {}
    """Face registration with 3 angles - OPTIMIZED"""
    
    def __init__(self, main_app, employee_code):
        self.main_app = main_app
        self.api_client = main_app.api_client
        self.ai_processor = main_app.ai_processor
        self.camera_manager = main_app.camera_manager
        self.employee_code = employee_code
        
        # DEBUG MODE: Bật để xem giá trị yaw/pitch thực tế
        self.DEBUG_MODE = True  # Set False khi đã tune xong
        
        # Colors (unchanged)
        self.colors = {
            'bg_dark': '#0a0e14',
            'bg_card': '#121820',
            'bg_card_light': '#1a222d',
            'bg_card_hover': '#242d3a',
            'accent_primary': '#00d4aa',
            'accent_blue': '#0ea5e9',
            'accent_cyan': '#22d3ee',
            'accent_orange': '#f59e0b',
            'accent_red': '#ef4444',
            'accent_green': '#10b981',
            'accent_purple': '#a855f7',
            'text_primary': '#f1f5f9',
            'text_secondary': '#94a3b8',
            'text_muted': '#64748b',
            'border': '#2a3441',
        }

        # Liveness tracker không dùng khi đăng ký (chỉ dùng khi check-in)
        # self.liveness_tracker = OptimizedLivenessTracker()
        
        # 3 angles: forward, left, right
        self.angles = [
            ("Face Forward", "Look straight at camera", self.colors['accent_green'], ""),
            ("Turn Left", "Rotate face to your left", self.colors['accent_blue'], "↖️"),
            ("Turn Right", "Rotate face to your right", self.colors['accent_blue'], "↗️"),
        ]
        
        self.current_angle_index = 0
        self.captured_embeddings = []
        
        # Stability - OPTIMIZED: giảm threshold từ 15 → 10 frames (nhanh hơn)
        self.stability_threshold = 10
        self.stable_frames = 0
        self.last_face_position = None
        
        # Progress-based capture (replaces countdown)
        self.capture_progress = 0  # 0-100
        self.progress_increase = 10  # percent per frame when stable
        self.progress_decrease = 8   # percent per frame when unstable
        self.is_progress_capturing = False
        
        # State
        self.is_capturing = False
        self.registration_complete = False
        self.waiting_for_next_angle = False
        self.is_dialog_closing = False  # NEW: Flag để dừng camera thread khi dialog đóng
        
        # OPTIMIZED: Chỉ init MediaPipe 1 lần
        self._init_mediapipe()
        # TTS
        self.tts = None
        self.use_gtts = False
        self.tts_lock = threading.Lock()
        self.last_spoken_angle = -1
        self._init_tts()
        
        # UI
        self.dialog = tk.Toplevel(main_app.root)
        self.dialog.title("Face Registration System")
        self.dialog.geometry("1200x800")
        self.dialog.configure(bg=self.colors['bg_dark'])
        self.dialog.transient(main_app.root)
        self.dialog.grab_set()
        self._center_window()
        
        self.setup_ui()
        self.dialog.after(100, self.start_camera_loop)
        self.dialog.after(500, self.update_instruction)  # Delay để UI render xong
    
    def _init_mediapipe(self):
        """OPTIMIZED: Init MediaPipe 1 lần duy nhất"""
        try:
            import mediapipe as mp
            self.mp_face_mesh = mp.solutions.face_mesh
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                static_image_mode=False,
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.4,
                min_tracking_confidence=0.4
            )
        except Exception as e:
            print(f" MediaPipe init failed: {e}")
            self.face_mesh = None
    
    def _init_tts(self):
        """OPTIMIZED: TTS init riêng"""
        try:
            if USE_PYTTSX3:
                self.tts = pyttsx3.init()
                self.tts.setProperty('rate', 160)
                self.tts.setProperty('volume', 0.9)
                voices = self.tts.getProperty('voices')
                for voice in voices:
                    if 'zira' in voice.name.lower() or 'en-us' in voice.id.lower():
                        self.tts.setProperty('voice', voice.id)
                        break
            elif USE_GTTS:
                pygame.mixer.init()
                self.use_gtts = True
        except Exception as e:
            print(f" TTS init failed: {e}")
    
    def _center_window(self):
        """OPTIMIZED: Center window logic riêng"""
        self.dialog.update_idletasks()
        try:
            x = (self.dialog.winfo_screenwidth() - 1200) // 2
            y = (self.dialog.winfo_screenheight() - 800) // 2
            self.dialog.geometry(f"1200x800+{x}+{y}")
        except:
            pass
    
    def setup_ui(self):
        """Setup UI - GIỮ NGUYÊN 100%"""
        
        # ========== HEADER ==========
        header = tk.Frame(self.dialog, bg=self.colors['bg_card'], height=70)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        header_inner = tk.Frame(header, bg=self.colors['bg_card'])
        header_inner.pack(fill=tk.BOTH, expand=True, padx=30, pady=15)
        
        left_header = tk.Frame(header_inner, bg=self.colors['bg_card'])
        left_header.pack(side=tk.LEFT)
        
        tk.Label(left_header, text="◉", font=("Segoe UI", 24), 
                bg=self.colors['bg_card'], fg=self.colors['accent_primary']).pack(side=tk.LEFT, padx=(0, 10))
        
        title_frame = tk.Frame(left_header, bg=self.colors['bg_card'])
        title_frame.pack(side=tk.LEFT)
        
        tk.Label(title_frame, text="FACE REGISTRATION", font=("Segoe UI", 16, "bold"),
            bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(anchor="w")
        tk.Label(title_frame, text=f"{len(self.angles)}-Angle Biometric Capture System", font=("Segoe UI", 9),
            bg=self.colors['bg_card'], fg=self.colors['text_muted']).pack(anchor="w")
        
        right_header = tk.Frame(header_inner, bg=self.colors['bg_card'])
        right_header.pack(side=tk.RIGHT)
        
        self.header_progress = tk.Label(right_header, text=f"STEP 1 OF {len(self.angles)}", 
                        font=("Segoe UI", 11, "bold"),
                        bg=self.colors['accent_primary'], fg=self.colors['bg_dark'],
                        padx=20, pady=8)
        self.header_progress.pack(side=tk.RIGHT)
        
        content = tk.Frame(self.dialog, bg=self.colors['bg_dark'])
        content.pack(fill=tk.BOTH, expand=True, padx=25, pady=20)
        
        # ========== LEFT PANEL ==========
        left_panel = tk.Frame(content, bg=self.colors['bg_card'])
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        

        cam_header = tk.Frame(left_panel, bg=self.colors['bg_card'])
        cam_header.pack(fill=tk.X, padx=20, pady=(20, 10))

        cam_title_frame = tk.Frame(cam_header, bg=self.colors['bg_card'])
        cam_title_frame.pack(side=tk.LEFT)

        tk.Label(cam_title_frame, text="● LIVE", font=("Segoe UI", 9, "bold"),
            bg=self.colors['bg_card'], fg=self.colors['accent_red']).pack(side=tk.LEFT, padx=(0, 8))
        tk.Label(cam_title_frame, text="Camera Feed", font=("Segoe UI", 11, "bold"),
            bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(side=tk.LEFT)

        # Quality badge (new)
        self.quality_badge = tk.Label(cam_header, text="Q: --", 
                         font=("Segoe UI", 9, "bold"),
                         bg=self.colors['bg_card_light'], fg=self.colors['accent_orange'],
                         padx=10, pady=4)
        self.quality_badge.pack(side=tk.RIGHT, padx=(0, 8))

        self.status_badge = tk.Label(cam_header, text="INITIALIZING", 
                         font=("Segoe UI", 9, "bold"),
                         bg=self.colors['accent_orange'], fg="white",
                         padx=12, pady=4)
        self.status_badge.pack(side=tk.RIGHT)
        
        cam_container = tk.Frame(left_panel, bg=self.colors['border'], padx=2, pady=2)
        cam_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.camera_canvas = tk.Label(cam_container, bg='#000000', text="Starting camera...",
                                      font=("Segoe UI", 14), fg=self.colors['text_muted'])
        self.camera_canvas.pack(fill=tk.BOTH, expand=True)
        
        stability_frame = tk.Frame(left_panel, bg=self.colors['bg_card'])
        stability_frame.pack(fill=tk.X, padx=20, pady=(10, 20))
        
        stab_header = tk.Frame(stability_frame, bg=self.colors['bg_card'])
        stab_header.pack(fill=tk.X, pady=(0, 8))
        
        tk.Label(stab_header, text="STABILITY METER", font=("Segoe UI", 9, "bold"),
                bg=self.colors['bg_card'], fg=self.colors['text_muted']).pack(side=tk.LEFT)
        
        self.progress_label = tk.Label(stab_header, text="0%", font=("Segoe UI", 10, "bold"),
                                       bg=self.colors['bg_card'], fg=self.colors['accent_cyan'])
        self.progress_label.pack(side=tk.RIGHT)
        
        progress_container = tk.Frame(stability_frame, bg=self.colors['bg_card_light'], height=8)
        progress_container.pack(fill=tk.X)
        progress_container.pack_propagate(False)
        
        self.progress_fill = tk.Frame(progress_container, bg=self.colors['accent_cyan'], width=0)
        self.progress_fill.pack(side=tk.LEFT, fill=tk.Y)
        
        # ========== RIGHT PANEL ==========
        right_panel = tk.Frame(content, bg=self.colors['bg_card'], width=380)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(12, 0))
        right_panel.pack_propagate(False)
        
        emp_card = tk.Frame(right_panel, bg=self.colors['bg_card_light'])
        emp_card.pack(fill=tk.X, padx=20, pady=20)
        
        emp_inner = tk.Frame(emp_card, bg=self.colors['bg_card_light'])
        emp_inner.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(emp_inner, text="REGISTERING", font=("Segoe UI", 9),
                bg=self.colors['bg_card_light'], fg=self.colors['text_muted']).pack(anchor="w")
        
        self.employee_label = tk.Label(emp_inner, text=self.employee_code, 
                                       font=("Segoe UI", 18, "bold"),
                                       bg=self.colors['bg_card_light'], 
                                       fg=self.colors['text_primary'])
        self.employee_label.pack(anchor="w", pady=(5, 0))
        
        inst_container = tk.Frame(right_panel, bg=self.colors['accent_primary'], padx=2, pady=2)
        inst_container.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        inst_card = tk.Frame(inst_container, bg=self.colors['bg_card_light'])
        inst_card.pack(fill=tk.BOTH, expand=True)
        
        inst_inner = tk.Frame(inst_card, bg=self.colors['bg_card_light'])
        inst_inner.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Label(inst_inner, text="CURRENT INSTRUCTION", font=("Segoe UI", 9, "bold"),
                bg=self.colors['bg_card_light'], fg=self.colors['accent_primary']).pack(anchor="w")
        
        self.instruction_emoji = tk.Label(inst_inner, text="", font=("Segoe UI", 36),
                                          bg=self.colors['bg_card_light'])
        self.instruction_emoji.pack(pady=(15, 10))
        
        self.instruction_label = tk.Label(inst_inner, text="Face Forward", 
                                          font=("Segoe UI", 16, "bold"),
                                          bg=self.colors['bg_card_light'], 
                                          fg=self.colors['text_primary'])
        self.instruction_label.pack()
        
        self.instruction_desc = tk.Label(inst_inner, text="Look straight at camera",
                                         font=("Segoe UI", 10),
                                         bg=self.colors['bg_card_light'],
                                         fg=self.colors['text_secondary'])
        self.instruction_desc.pack(pady=(5, 0))
        
        steps_frame = tk.Frame(right_panel, bg=self.colors['bg_card'])
        steps_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Label(steps_frame, text="CAPTURE PROGRESS", font=("Segoe UI", 9, "bold"),
                bg=self.colors['bg_card'], fg=self.colors['text_muted']).pack(anchor="w", pady=(0, 15))
        
        self.angle_frames = []
        self.angle_labels = []
        self.angle_icons = []
        
        for i, (text, desc, color, emoji) in enumerate(self.angles):
            step_frame = tk.Frame(steps_frame, bg=self.colors['bg_card'])
            step_frame.pack(fill=tk.X, pady=4)
            
            circle = tk.Label(step_frame, text=str(i+1), font=("Segoe UI", 9, "bold"),
                              bg=self.colors['bg_card_light'], fg=self.colors['text_muted'],
                              width=3, height=1, padx=2, pady=2)
            circle.pack(side=tk.LEFT, padx=(0, 12))
            
            step_text = tk.Label(step_frame, text=text, font=("Segoe UI", 10),
                                 bg=self.colors['bg_card'], fg=self.colors['text_secondary'],
                                 anchor="w")
            step_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            self.angle_frames.append(step_frame)
            self.angle_labels.append(step_text)
            self.angle_icons.append(circle)
        
        tips_frame = tk.Frame(right_panel, bg=self.colors['bg_card_light'])
        tips_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tips_inner = tk.Frame(tips_frame, bg=self.colors['bg_card_light'])
        tips_inner.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(tips_inner, text=" TIPS", font=("Segoe UI", 9, "bold"),
                bg=self.colors['bg_card_light'], fg=self.colors['accent_orange']).pack(anchor="w", pady=(0, 10))
        
        tips = [
            "Keep face inside the guide oval",
            "Ensure good lighting on face",
            "Stay still when bar fills up",
            "Auto-capture when bar is full"
        ]
        
        for tip in tips:
            tip_row = tk.Frame(tips_inner, bg=self.colors['bg_card_light'])
            tip_row.pack(fill=tk.X, pady=2)
            tk.Label(tip_row, text="•", font=("Segoe UI", 8),
                     bg=self.colors['bg_card_light'], fg=self.colors['text_muted']).pack(side=tk.LEFT, padx=(0, 8))
            tk.Label(tip_row, text=tip, font=("Segoe UI", 9),
                     bg=self.colors['bg_card_light'], fg=self.colors['text_secondary'],
                     anchor="w").pack(side=tk.LEFT)
        
        btn_frame = tk.Frame(right_panel, bg=self.colors['bg_card'])
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=20)
        
        self.cancel_btn = tk.Button(btn_frame, text="✕  CANCEL REGISTRATION", 
                                   command=self.close,
                                   bg=self.colors['bg_card_light'], 
                                   fg=self.colors['text_secondary'],
                                   font=("Segoe UI", 10, "bold"), 
                                   relief=tk.FLAT, 
                                   cursor="hand2",
                                   activebackground=self.colors['accent_red'],
                                   activeforeground="white",
                                   pady=12)
        self.cancel_btn.pack(fill=tk.X)
        
        self.cancel_btn.bind("<Enter>", lambda e: self.cancel_btn.config(bg=self.colors['bg_card_hover']))
        self.cancel_btn.bind("<Leave>", lambda e: self.cancel_btn.config(bg=self.colors['bg_card_light']))
    
    def update_progress_bar(self, value):
        """Update progress bar - OPTIMIZED"""
        percentage = min(100, int((value / self.stability_threshold) * 100))
        self.progress_label.config(text=f"{percentage}%")
        
        try:
            parent_width = self.progress_fill.master.winfo_width()
            fill_width = int((value / self.stability_threshold) * parent_width)
            self.progress_fill.config(width=max(0, fill_width))
            
            # Color based on progress
            if percentage >= 100:
                color = self.colors['accent_green']
            elif percentage >= 50:
                color = self.colors['accent_cyan']
            else:
                color = self.colors['accent_orange']
            
            self.progress_fill.config(bg=color)
            self.progress_label.config(fg=color)
        except:
            pass
    
    def update_instruction(self):
        """Update instruction UI + TTS"""
        if self.current_angle_index >= len(self.angles) or self.current_angle_index == self.last_spoken_angle:
            return
        
        text, desc, color, emoji = self.angles[self.current_angle_index]
        
        self.instruction_emoji.config(text=emoji)
        self.instruction_label.config(text=text)
        self.instruction_desc.config(text=desc)
        self.header_progress.config(text=f"STEP {self.current_angle_index + 1} OF {len(self.angles)}")
        self.status_badge.config(text="DETECTING", bg=self.colors['accent_blue'])
        
        # Update step indicators
        for i, (label, icon) in enumerate(zip(self.angle_labels, self.angle_icons)):
            if i < self.current_angle_index:
                icon.config(text="", bg=self.colors['accent_green'], fg="white")
                label.config(fg=self.colors['accent_green'])
            elif i == self.current_angle_index:
                icon.config(text="●", bg=self.colors['accent_primary'], fg=self.colors['bg_dark'])
                label.config(fg=self.colors['text_primary'], font=("Segoe UI", 10, "bold"))
            else:
                icon.config(text=str(i+1), bg=self.colors['bg_card_light'], fg=self.colors['text_muted'])
                label.config(fg=self.colors['text_secondary'], font=("Segoe UI", 10))
        
        # TTS
        if self.last_spoken_angle != self.current_angle_index:
            short_text = text.replace(" 45°", "").replace(" slightly", "")
            self.speak(short_text)
            self.last_spoken_angle = self.current_angle_index
    
    def start_camera_loop(self):
        """Start camera"""
        if not self.camera_manager.camera_running:
            if not self.camera_manager.start_camera():
                messagebox.showerror("Error", "Cannot start camera!")
                self.dialog.destroy()
                return
        self.update_camera_preview()
    
    def update_camera_preview(self):
        """ FIXED: Camera loop với proper face_roi handling"""
        if self.registration_complete or not self.dialog.winfo_exists():
            return

        if not self.camera_manager.camera_running:
            return

        try:
            ret, frame = self.camera_manager.camera.read()
            if not ret:
                return

            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]

            # Processing complete state
            if self.current_angle_index >= len(self.angles):
                overlay = frame.copy()
                cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
                frame = cv2.addWeighted(overlay, 0.8, frame, 0.2, 0)

                cv2.putText(frame, "PROCESSING", (w//2-120, h//2-10),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 212, 170), 2, cv2.LINE_AA)
                cv2.putText(frame, "Please wait...", (w//2-90, h//2+30),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (148, 163, 184), 1, cv2.LINE_AA)

                self._display_frame(frame)
                return

            #  FIX: Detect face và extract ROI đúng cách
            faces = self.ai_processor.detect_face(frame)
            allow_capture = False
            face_roi_image = None  #  Numpy array để pass vào quality check
            quality_score = 0
            quality_issues = []
            metrics = {}

            if faces and self.face_mesh:
                #  FIX: faces[0] là dict có keys: 'center', 'bbox', 'roi'
                face_dict = faces[0]
                face_roi_image = face_dict['roi']  #  Đây là numpy array (160x160)
                center_x, center_y = face_dict['center']
                bbox_x, bbox_y, bbox_w, bbox_h = face_dict['bbox']
                
                # Run MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = self.face_mesh.process(rgb_frame)
                
                if results.multi_face_landmarks:
                    landmarks = results.multi_face_landmarks[0].landmark
                    
                    # Calculate bbox from landmarks
                    xs = [l.x * w for l in landmarks]
                    ys = [l.y * h for l in landmarks]
                    x_min, x_max = int(min(xs)), int(max(xs))
                    y_min, y_max = int(min(ys)), int(max(ys))
                    lm_bbox_w, lm_bbox_h = x_max - x_min, y_max - y_min
                    face_area_ratio = (lm_bbox_w * lm_bbox_h) / (w * h)
                    
                    #  FIX: Pass numpy array vào quality check
                    quality_score, quality_issues, metrics = self._check_image_quality(
                        frame, face_roi_image, face_area_ratio
                    )

                    # Update quality badge
                    if quality_score >= 80:
                        q_color = self.colors['accent_green']
                    elif quality_score >= 60:
                        q_color = self.colors['accent_blue']
                    else:
                        q_color = self.colors['accent_red']
                    
                    self.quality_badge.config(text=f"Q: {quality_score}", fg=q_color)
                    if quality_issues:
                        self.quality_badge.config(text=f"Q: {quality_score} ({quality_issues[0]})")

                    # Draw guide oval
                    face_center_x = (x_min + x_max) // 2
                    face_center_y = (y_min + y_max) // 2
                    
                    if quality_score >= 80:
                        oval_color = (0, 212, 170)
                    elif quality_score >= 60:
                        oval_color = (14, 165, 233)
                    else:
                        oval_color = (239, 68, 68)
                    
                    cv2.ellipse(frame, (face_center_x, face_center_y), 
                            (int(lm_bbox_w * 0.6), int(lm_bbox_h * 0.7)),
                            0, 0, 360, oval_color, 2, cv2.LINE_AA)
                    
                    self._draw_corner_markers(frame, face_center_x, face_center_y, 
                                            int(lm_bbox_w * 1.2), int(lm_bbox_h * 1.4))

                    # Calculate angles
                    yaw, pitch = self._calculate_angles(landmarks, w)
                    allow_angle = self._check_angle_match(yaw, pitch)
                    allow_quality = quality_score >= 80
                    allow_capture = allow_angle and allow_quality

                    # Debug output
                    if self.DEBUG_MODE:
                        angle_name = self.angles[self.current_angle_index][0]
                        req_text = self._get_angle_requirement(angle_name.lower())
                        match_status = "MATCH! (Ready)" if allow_capture else "NOT MATCH"
                        print(f"\n[ANGLE {self.current_angle_index + 1}/3: {angle_name.upper()}]")
                        print(f"  Yaw: {yaw:+7.2f} | Pitch: {pitch:+7.2f}")
                        print(f"  Requirement: {req_text}")
                        print(f"  Pose Match: {match_status}")
                        print(f"  Quality: {quality_score} | Issues: {quality_issues}")
                        print(f"  Progress: {self.capture_progress}%")
                        print("-" * 70)

                    # Display info on frame
                    cv2.putText(frame, f"Quality: {quality_score}/100", (10, h-90),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, oval_color, 2, cv2.LINE_AA)
                    if quality_issues:
                        cv2.putText(frame, f"Issues: {', '.join(quality_issues)}", (10, h-60),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (239, 68, 68), 1, cv2.LINE_AA)

                    debug_text = f"Yaw: {yaw:+6.1f} | Pitch: {pitch:+6.1f}"
                    cv2.putText(frame, debug_text, (10, h-30),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1, cv2.LINE_AA)

                    # Progress control
                    if not self.waiting_for_next_angle:
                        if allow_capture:
                            self.capture_progress = min(100, self.capture_progress + self.progress_increase)
                        else:
                            self.capture_progress = max(0, self.capture_progress - self.progress_decrease)
                        self.update_progress_bar(self.capture_progress / 10)

                        if self.capture_progress >= 100:
                            self.status_badge.config(text="CAPTURING", bg=self.colors['accent_green'])
                        elif allow_capture:
                            self.status_badge.config(text="HOLD STILL", bg=self.colors['accent_blue'])
                        elif allow_angle:
                            self.status_badge.config(text="IMPROVE QUALITY", bg=self.colors['accent_orange'])
                        else:
                            self.status_badge.config(text="ADJUST POSE", bg=self.colors['accent_orange'])

                        #  FIX: Pass face_roi_image (numpy array) thay vì face_dict
                        if (self.capture_progress >= 100 and not self.is_progress_capturing and allow_capture):
                            self.is_progress_capturing = True
                            self.speak("Captured")
                            self.capture_angle(face_roi_image, quality_score, quality_issues, metrics)
                    else:
                        self.capture_progress = 0
                        self.update_progress_bar(0)

            # No face detected
            if not faces:
                cv2.putText(frame, "Position face in oval", (w//2-140, h//2),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (148, 163, 184), 2, cv2.LINE_AA)
                self.capture_progress = 0
                self.update_progress_bar(0)
                self.status_badge.config(text="SEARCHING", bg=self.colors['accent_red'])

            self._display_frame(frame)

        except Exception as e:
            if "list index out of range" not in str(e):
                print(f" Preview error: {e}")
                import traceback
                traceback.print_exc()

        # NEW: Check flag để dừng camera loop nếu dialog đang đóng
        if not self.is_dialog_closing and self.dialog.winfo_exists() and not self.registration_complete:
            self.dialog.after(30, self.update_camera_preview)

    
    def _draw_corner_markers(self, frame, cx, cy, oval_w, oval_h):
        """Draw corner markers - OPTIMIZED helper"""
        marker_size = 15
        marker_thickness = 2
        color = (0, 212, 170)
        
        corners = [
            (cx - oval_w//2, cy - oval_h//2, [(marker_size, 0), (0, marker_size)]),
            (cx + oval_w//2, cy - oval_h//2, [(-marker_size, 0), (0, marker_size)]),
            (cx - oval_w//2, cy + oval_h//2, [(marker_size, 0), (0, -marker_size)]),
            (cx + oval_w//2, cy + oval_h//2, [(-marker_size, 0), (0, -marker_size)]),
        ]
        
        for x, y, offsets in corners:
            for dx, dy in offsets:
                cv2.line(frame, (x, y), (x + dx, y + dy), color, marker_thickness, cv2.LINE_AA)
    
    def _calculate_angles(self, landmarks, w):
        """Calculate yaw and pitch - WITH CALIBRATION TUNING"""
        nose = landmarks[1]
        left_eye = landmarks[33]
        right_eye = landmarks[263]
        chin = landmarks[152]
        forehead = landmarks[10]
        
        # === YAW (Quay trái/phải) ===
        # Cách tính: Vị trí mũi so với trung điểm 2 mắt
        eye_center_x = (left_eye.x + right_eye.x) / 2
        nose_offset_x = (nose.x - eye_center_x) * w  # pixels
        
        # TUNING: Điều chỉnh multiplier nếu cần
        yaw = nose_offset_x * 1.0  # Tăng nếu muốn nhạy hơn (1.2, 1.5)
        
        # === PITCH (Ngước/cúi) ===
        # Cách tính: Vị trí mũi so với trung điểm 2 mắt (theo chiều Y)
        eye_center_y = (left_eye.y + right_eye.y) / 2
        nose_offset_y = (nose.y - eye_center_y)
        
        # TUNING: Điều chỉnh multiplier cho pitch
        pitch = nose_offset_y * 300  # Giảm xuống 200-250 nếu quá nhạy
        
        return yaw, pitch
    
    def _check_angle_match(self, yaw, pitch):
        """Check angle match - TUNED CHO WEBCAM LAPTOP"""
        angle_name = self.angles[self.current_angle_index][0].lower()
        
        # ========================================
        # THAY ĐỔI CÁC NGƯỠNG DƯỚI ĐÂY THEO GIÁ TRỊ BẠN THẤY TRONG DEBUG
        # ========================================
        
        if "forward" in angle_name:
            # Laptop: Yaw thường lệch nhẹ, pitch hơi dương
            return (abs(yaw) < 20 and -20 < pitch < 40)   # Nới lỏng hơn
        elif "left" in angle_name:
            # Xoay trái: yaw ÂM (nhưng trên laptop có thể cần âm ít hơn)
            return (yaw < -15 and -30 < pitch < 50)       # yaw < -15 (âm)
        elif "right" in angle_name:
            # Xoay phải: yaw DƯƠNG
            return (yaw > 15 and -30 < pitch < 50)        # yaw > +15 (dương)
        return False
    
    def _get_angle_requirement(self, angle_name):
        """Get requirement text for current angle - FOR DEBUG (3 angles only)"""
        angle_lower = angle_name.lower()
        if "forward" in angle_lower:
            return "Need: |Yaw| < 15, -10 < Pitch < 30"
        elif "left" in angle_lower:
            return "Need: Yaw < -10 (turn LEFT)"
        elif "right" in angle_lower:
            return "Need: Yaw > +10 (turn RIGHT)"
        return ""
    
    # Removed: _draw_countdown (no countdown in 3-angle version)
    
    def _display_frame(self, frame):
        """Display frame on canvas - OPTIMIZED helper with safety check"""
        try:
            # Safety check: nếu dialog đang đóng, không update UI
            if self.is_dialog_closing or not self.dialog.winfo_exists():
                return
            
            # Safety check: canvas tồn tại
            if not hasattr(self, 'camera_canvas') or not self.camera_canvas.winfo_exists():
                return
            
            img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            img = img.resize((640, 480), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.camera_canvas.configure(image=photo, text="")
            self.camera_canvas.image = photo
        except tk.TclError:
            # Widget already destroyed, ignore
            self.is_dialog_closing = True
            pass
        except Exception as e:
            # Silently ignore errors during dialog closing
            if not self.is_dialog_closing:
                print(f"Display frame error: {e}")
    
    # Countdown logic removed; replaced by progress-based auto-capture
    
    def capture_angle(self, face_roi_image, quality_score=None, quality_issues=None, metrics=None):
        """ FIXED: Nhận numpy array thay vì dict"""
        try:
            #  face_roi_image là numpy array (160x160)
            # Kiểm tra để chắc chắn
            if not isinstance(face_roi_image, np.ndarray):
                print(f" ERROR: face_roi_image is not numpy array: {type(face_roi_image)}")
                self.speak("Error")
                self.reset_capture()
                return
            
            # Get embeddings
            embedding_full = self.ai_processor.get_embedding(face_roi_image, extract_upper=False)
            if embedding_full is None:
                print(" ERROR: Cannot get full embedding")
                self.speak("Error")
                self.reset_capture()
                return

            embedding_upper = self.ai_processor.get_embedding(face_roi_image, extract_upper=True)
            if embedding_upper is None:
                embedding_upper = embedding_full

            # Store quality info for weighted averaging
            self.captured_embeddings.append({
                'full': embedding_full,
                'upper': embedding_upper,
                'quality_score': quality_score if quality_score is not None else 0,
                'quality_issues': quality_issues if quality_issues is not None else [],
                'metrics': metrics if metrics is not None else {}
            })

            print(f" Captured angle {self.current_angle_index + 1}/{len(self.angles)} | Quality: {quality_score}")
            self.status_badge.config(text="CAPTURED!", bg=self.colors['accent_green'])

            self.current_angle_index += 1
            self.is_progress_capturing = False

            if self.current_angle_index < len(self.angles):
                self.waiting_for_next_angle = True
                self.reset_capture()
                self.dialog.after(1000, self.allow_next_angle)  # 1s delay
            else:
                self.speak("Complete")
                self.registration_complete = True
                self.status_badge.config(text="FINALIZING", bg=self.colors['accent_purple'])
                self.finalize_registration()

        except Exception as e:
            print(f" Capture error: {e}")
            import traceback
            traceback.print_exc()
            self.speak("Error")
            self.reset_capture()
    
    def _calculate_cosine_similarity(self, vec1, vec2):
        """Calculate cosine similarity between two vectors"""
        try:
            # Normalize vectors
            v1 = np.array(vec1, dtype=np.float32)
            v2 = np.array(vec2, dtype=np.float32)
            
            # Normalize to unit vectors
            norm1 = np.linalg.norm(v1)
            norm2 = np.linalg.norm(v2)
            
            if norm1 < 1e-6 or norm2 < 1e-6:
                return 0.0
            
            v1 = v1 / norm1
            v2 = v2 / norm2
            
            # Cosine similarity = dot product of normalized vectors
            similarity = np.dot(v1, v2)
            return float(np.clip(similarity, -1.0, 1.0))  # Ensure in [-1, 1]
        except Exception as e:
            print(f"Cosine similarity calculation error: {e}")
            return 0.0

    def _validate_three_embeddings(self, embeddings):
        """Validate that all 3 embeddings are from same person (cosine similarity check)
        
        Returns:
            (is_valid, similarity_scores, error_message)
        """
        SIMILARITY_THRESHOLD = 0.75  # Threshold: if similarity < 0.75, reject
        
        if len(embeddings) < 3:
            return False, [], "Need exactly 3 embeddings"
        
        # Calculate similarity between all pairs
        similarity_pairs = [
            (0, 1, self._calculate_cosine_similarity(embeddings[0], embeddings[1])),  # Image 1 vs 2
            (0, 2, self._calculate_cosine_similarity(embeddings[0], embeddings[2])),  # Image 1 vs 3
            (1, 2, self._calculate_cosine_similarity(embeddings[1], embeddings[2])),  # Image 2 vs 3
        ]
        
        # Check if all similarities meet threshold
        all_valid = True
        error_details = []
        
        for idx1, idx2, similarity in similarity_pairs:
            angle_names = [self.angles[idx1], self.angles[idx2]]
            print(f"Similarity between {angle_names[0]} and {angle_names[1]}: {similarity:.4f}")
            
            if similarity < SIMILARITY_THRESHOLD:
                all_valid = False
                error_details.append(
                    f"Images {idx1+1} ({angle_names[0]}) and {idx2+1} ({angle_names[1]}): {similarity:.3f}"
                )
        
        if not all_valid:
            error_msg = (
                f"❌ Registration Failed: Images are NOT from same person!\n\n"
                f"Similarity check (need >= {SIMILARITY_THRESHOLD}):\n"
            )
            for detail in error_details:
                error_msg += f"  • {detail}\n"
            error_msg += (
                f"\n⚠️ Possible reasons:\n"
                f"  • Different people captured (A captured 2 images, B captured 1)\n"
                f"  • Poor image quality in some angles\n"
                f"  • Significant lighting changes\n\n"
                f"Please try registration again with proper lighting and same person."
            )
            return False, similarity_pairs, error_msg
        
        return True, similarity_pairs, None

    def finalize_registration(self):
        """Finalize and send to API (weighted average by quality_score)"""
        try:
            # Weighted average for full and upper embeddings
            full_embeddings = [item['full'] for item in self.captured_embeddings]
            upper_embeddings = [item['upper'] for item in self.captured_embeddings]
            quality_scores = [max(0, item.get('quality_score', 0)) for item in self.captured_embeddings]
            # Avoid all-zero weights
            if sum(quality_scores) == 0:
                quality_scores = [1 for _ in quality_scores]

            # ===== NEW: Validate all 3 embeddings are from same person =====
            is_valid, similarity_pairs, error_msg = self._validate_three_embeddings(full_embeddings)
            
            if not is_valid:
                messagebox.showerror("Registration Validation Failed", error_msg)
                print("[VALIDATION FAILED] 3 embeddings are NOT from same person")
                print(f"Similarity scores: {similarity_pairs}")
                return
            
            print("[VALIDATION PASSED] All 3 embeddings confirmed to be from same person")
            for idx1, idx2, sim in similarity_pairs:
                print(f"  • {self.angles[idx1]} vs {self.angles[idx2]}: {sim:.4f} ✓")
            # ===== END: Validation =====

            # Weighted average function
            def weighted_average(embeddings, weights):
                weights = np.array(weights, dtype=np.float32)
                weights = np.maximum(weights, 1e-3)
                weights = weights / np.sum(weights)
                arr = np.stack(embeddings, axis=0)
                avg = np.sum(arr * weights[:, None], axis=0)
                norm = np.linalg.norm(avg)
                if norm > 0:
                    avg = avg / norm
                return avg

            combined_full = weighted_average(full_embeddings, quality_scores)
            combined_upper = weighted_average(upper_embeddings, quality_scores)

            # Encode to base64
            face_vector_full_b64 = self.ai_processor.encode_vector_to_base64(combined_full)
            face_vector_upper_b64 = self.ai_processor.encode_vector_to_base64(combined_upper)

            if not face_vector_full_b64:
                messagebox.showerror("Error", "Cannot encode face vector!")
                return

            # Always send both vectors to API (for mask support)
            success = self.api_client.register_face_vector(
                self.employee_code,
                face_vector_full_b64,
                face_vector_upper_b64
            )

            if success:
                self.speak("Success")
                messagebox.showinfo(
                    "Success",
                    f" Face registered successfully!\n\n"
                    f"Employee: {self.employee_code}\n"
                    f"Angles: {len(self.angles)}\n"
                    f"Mask support: Enabled"
                )
                # NEW: Set flag trước khi destroy để dừng camera thread
                self.is_dialog_closing = True
                self.registration_complete = True
                self.dialog.after(100, self.dialog.destroy)  # Delay nhẹ để camera thread nhận flag
            else:
                messagebox.showerror("Error", "Registration failed!")

        except Exception as e:
            print(f" Finalize error: {e}")
            messagebox.showerror("Error", f"Registration failed: {e}")
    
    def reset_capture(self):
        """Reset capture state (progress-based)"""
        self.is_progress_capturing = False
        self.capture_progress = 0
        self.last_face_position = None
        self.update_progress_bar(0)
    
    def speak(self, text):
        """Non-blocking TTS - OPTIMIZED"""
        def _speak():
            with self.tts_lock:
                try:
                    if self.use_gtts:
                        tts = gTTS(text=text, lang='en')
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as fp:
                            temp_file = fp.name
                            tts.save(temp_file)
                        pygame.mixer.music.load(temp_file)
                        pygame.mixer.music.play()
                        while pygame.mixer.music.get_busy():
                            pygame.time.Clock().tick(10)
                        try:
                            os.remove(temp_file)
                        except:
                            pass
                    elif self.tts:
                        try:
                            self.tts.stop()
                        except:
                            pass
                        self.tts.say(text)
                        self.tts.runAndWait()
                except Exception as e:
                    print(f"TTS error: {e}")
        
        if self.use_gtts or self.tts:
            threading.Thread(target=_speak, daemon=True).start()
    
    def allow_next_angle(self):
        """Allow next angle capture"""
        self.waiting_for_next_angle = False
        self.update_instruction()
    
    def close(self):
        """Close dialog"""
        self.registration_complete = True
        if len(self.captured_embeddings) > 0:
            if messagebox.askyesno("Confirm", "Cancel registration?\nData will be lost."):
                if self.tts:
                    try:
                        self.tts.stop()
                    except:
                        pass
                self.dialog.destroy()
        else:
            if self.tts:
                try:
                    self.tts.stop()
                except:
                    pass
            self.dialog.destroy()