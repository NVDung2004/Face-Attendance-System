"""Face registration dialog with 5-angle capture - ENGLISH VERSION - FINAL"""

import tkinter as tk
from tkinter import messagebox, ttk
import cv2
from PIL import Image, ImageTk
import numpy as np
import threading
import os
import tempfile
import time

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
    """Face registration with 5 angles - CONFLICT-FREE VERSION"""
    
    def __init__(self, main_app, employee_code):
        self.main_app = main_app
        self.api_client = main_app.api_client
        self.colors = main_app.colors
        self.ai_processor = main_app.ai_processor
        self.camera_manager = main_app.camera_manager
        self.employee_code = employee_code
        
        # 5 angles
        self.angles = [
            ("Face forward", "👤 Look straight at camera", "#48cfa4"),
            ("Turn left 45°", "↖️ Rotate face to your left", "#64c8ff"),
            ("Turn right 45°", "↗️ Rotate face to your right", "#64c8ff"),
            ("Look up slightly", "⬆️ Tilt head up a bit", "#ffc864"),
            ("Look down slightly", "⬇️ Tilt head down a bit", "#ffc864"),
        ]
        
        self.current_angle_index = 0
        self.captured_embeddings = []
        
        # Stability tracking
        self.stability_threshold = 10
        self.stable_frames = 0
        self.last_face_position = None
        
        # Countdown
        self.countdown = 0
        self.countdown_active = False
        
        # State
        self.is_capturing = False
        self.registration_complete = False
        self.waiting_for_next_angle = False
        
        # DEBUG
        self.debug_frame_count = 0
        
        # TTS
        self.tts = None
        self.use_gtts = False
        self.tts_lock = threading.Lock()
        self.last_spoken_angle = -1
        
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
                print("✓ Using pyttsx3 (English)")
            elif USE_GTTS:
                pygame.mixer.init()
                self.use_gtts = True
                print("✓ Using gTTS (English)")
        except Exception as e:
            print(f"⚠️ TTS error: {e}")
        
        # Create dialog
        self.dialog = tk.Toplevel(main_app.root)
        self.dialog.title("Face Registration - 5 Angles")
        self.dialog.geometry("1000x750")
        self.dialog.configure(bg=self.colors['bg_dark'])
        self.dialog.transient(main_app.root)
        self.dialog.grab_set()
        
        self.setup_ui()
        self.dialog.after(100, self.start_camera_loop)
        self.dialog.after(1000, self.update_instruction)  # ← ĐỢI 1S
    
    def setup_ui(self):
        """Setup UI"""
        header = tk.Frame(self.dialog, bg=self.colors['accent_blue'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="📸 Face Registration - 5-Angle Technology",
                font=("Segoe UI", 18, "bold"), bg=self.colors['accent_blue'], fg="white").pack(pady=25)
        
        content = tk.Frame(self.dialog, bg=self.colors['bg_dark'])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # LEFT: Camera
        left_frame = tk.Frame(content, bg=self.colors['bg_card'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        cam_header = tk.Frame(left_frame, bg=self.colors['bg_card'])
        cam_header.pack(fill=tk.X, pady=10, padx=10)
        
        tk.Label(cam_header, text="📹 Live Camera", font=("Segoe UI", 12, "bold"),
                bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(side=tk.LEFT)
        
        self.angle_indicator = tk.Label(cam_header, text="Angle 1/5", font=("Segoe UI", 11, "bold"),
                                       bg=self.colors['accent_green'], fg="white", padx=15, pady=5)
        self.angle_indicator.pack(side=tk.RIGHT)
        
        self.camera_canvas = tk.Label(left_frame, bg='black', text="Starting camera...",
                                      font=("Segoe UI", 14), fg='white')
        self.camera_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        progress_frame = tk.Frame(left_frame, bg=self.colors['bg_card'])
        progress_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(progress_frame, text="Stability:", font=("Segoe UI", 10),
                bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(side=tk.LEFT, padx=(0, 10))
        
        self.progress_bar = ttk.Progressbar(progress_frame, length=400, mode='determinate', maximum=self.stability_threshold)
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.progress_label = tk.Label(progress_frame, text=f"0/{self.stability_threshold}",
                                       font=("Segoe UI", 10, "bold"), bg=self.colors['bg_card'], fg=self.colors['accent_cyan'])
        self.progress_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # RIGHT: Instructions
        right_frame = tk.Frame(content, bg=self.colors['bg_card'], width=350)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        info_frame = tk.Frame(right_frame, bg=self.colors['bg_card_light'])
        info_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(info_frame, text="👤 Employee Information", font=("Segoe UI", 11, "bold"),
                bg=self.colors['bg_card_light'], fg=self.colors['text_primary']).pack(pady=(10, 5))
        
        self.employee_label = tk.Label(info_frame, text=f"Code: {self.employee_code}", font=("Segoe UI", 10),
                                       bg=self.colors['bg_card_light'], fg=self.colors['text_secondary'])
        self.employee_label.pack(pady=(0, 10))
        
        inst_frame = tk.Frame(right_frame, bg=self.colors['accent_orange'])
        inst_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.instruction_label = tk.Label(inst_frame, text="Face forward", font=("Segoe UI", 14, "bold"),
                                         bg=self.colors['accent_orange'], fg="white", wraplength=300, justify=tk.CENTER, pady=20)
        self.instruction_label.pack(fill=tk.X)
        
        angles_frame = tk.Frame(right_frame, bg=self.colors['bg_card'])
        angles_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(angles_frame, text="📋 Progress:", font=("Segoe UI", 11, "bold"),
                bg=self.colors['bg_card'], fg=self.colors['text_primary']).pack(anchor="w", pady=(0, 10))
        
        self.angle_labels = []
        for i, (text, _, color) in enumerate(self.angles):
            label = tk.Label(angles_frame, text=f"○ {text}", font=("Segoe UI", 10),
                           bg=self.colors['bg_card'], fg=self.colors['text_secondary'], anchor="w")
            label.pack(fill=tk.X, pady=3)
            self.angle_labels.append(label)
        
        tips_frame = tk.Frame(right_frame, bg=self.colors['bg_card_light'])
        tips_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(tips_frame, text="💡 Tips:", font=("Segoe UI", 10, "bold"),
                bg=self.colors['bg_card_light'], fg=self.colors['accent_blue']).pack(anchor="w", padx=10, pady=(10, 5))
        
        for tip in ["• Keep face inside green oval", "• Good lighting required", "• Stay still when bar fills", "• Auto capture after countdown"]:
            tk.Label(tips_frame, text=tip, font=("Segoe UI", 9), bg=self.colors['bg_card_light'],
                    fg=self.colors['text_secondary'], anchor="w").pack(anchor="w", padx=10, pady=2)
        
        tk.Button(right_frame, text="Cancel", command=self.close, bg=self.colors['bg_card_light'],
                 fg=self.colors['text_primary'], font=("Segoe UI", 11), relief=tk.FLAT, cursor="hand2", pady=10).pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=15)
    
    def update_instruction(self):
        """Update UI + TTS (ONCE PER ANGLE)"""
        if self.current_angle_index >= len(self.angles) or self.current_angle_index == self.last_spoken_angle:
            return
        
        text, desc, color = self.angles[self.current_angle_index]
        
        self.instruction_label.config(text=f"{text}\n{desc}", bg=color)
        self.angle_indicator.config(text=f"Angle {self.current_angle_index + 1}/5")
        
        for i, label in enumerate(self.angle_labels):
            angle_text = self.angles[i][0]
            if i < self.current_angle_index:
                label.config(text=f"✓ {angle_text}", fg=self.colors['accent_green'])
            elif i == self.current_angle_index:
                label.config(text=f"▶ {angle_text}", fg=self.colors['accent_orange'], font=("Segoe UI", 10, "bold"))
            else:
                label.config(text=f"○ {angle_text}", fg=self.colors['text_secondary'], font=("Segoe UI", 10))
        
        # ✅ RÚT NGẮN TEXT CHO TTS
        if self.last_spoken_angle != self.current_angle_index:
            # Rút ngắn text: "Turn left 45°" → "Turn left"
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
        """Camera loop - CONFLICT-FREE"""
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
            
            self.debug_frame_count += 1

            # MediaPipe init
            if not hasattr(self, 'face_mesh'):
                import mediapipe as mp
                self.mp_face_mesh = mp.solutions.face_mesh
                self.face_mesh = self.mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1,
                    refine_landmarks=True, min_detection_confidence=0.4, min_tracking_confidence=0.4)
            
            faces = self.ai_processor.detect_face(frame)
            allow_capture = False
            guide_text = "Look at camera"

            # Processing complete
            if self.current_angle_index >= len(self.angles):
                cv2.putText(frame, "Processing...", (w//2-120, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0,255,0), 3)
                img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).resize((640,480), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.camera_canvas.configure(image=photo, text="")
                self.camera_canvas.image = photo
                return

            # Face detected
            if faces and not self.countdown_active:
                face_roi = faces[0]
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = self.face_mesh.process(rgb_frame)

                if results.multi_face_landmarks:
                    lm = results.multi_face_landmarks[0]
                    landmarks = lm.landmark

                    xs = [l.x * w for l in landmarks]
                    ys = [l.y * h for l in landmarks]
                    x_min, x_max = int(min(xs)), int(max(xs))
                    y_min, y_max = int(min(ys)), int(max(ys))
                    face_center_x = (x_min + x_max) // 2
                    face_center_y = (y_min + y_max) // 2
                    bbox_w = x_max - x_min
                    bbox_h = y_max - y_min

                    oval_w, oval_h = int(bbox_w * 1.5), int(bbox_h * 1.7)
                    cv2.ellipse(frame, (face_center_x, face_center_y), (oval_w//2, oval_h//2), 0, 0, 360, (0,255,0), 4)

                    nose = landmarks[1]
                    chin = landmarks[152]
                    left_eye = landmarks[33]
                    right_eye = landmarks[263]
                    yaw = (left_eye.x - right_eye.x) * 460
                    pitch = (chin.y - nose.y) * 460

                    angle_name = self.angles[self.current_angle_index][0].lower()

                    # Check angle
                    if "forward" in angle_name:
                        allow_capture = True
                        guide_text = "✓ PERFECT!"
                    elif "left" in angle_name or "right" in angle_name:
                        allow_capture = True
                        guide_text = "✓ GOOD!"
                    elif "up" in angle_name and pitch > 30:
                        allow_capture = True
                        guide_text = "✓ LOOK UP!"
                    elif "down" in angle_name and pitch > 50:
                        allow_capture = True
                        guide_text = "✓ LOOK DOWN!"

                    cv2.putText(frame, guide_text, (30, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.9, 
                               (0,255,0) if allow_capture else (255,128,0), 2)
                    cv2.putText(frame, f"Yaw:{yaw:+.0f} Pitch:{pitch:+.0f}", (30, 110), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)

                    # Stability check
                    if allow_capture and not self.waiting_for_next_angle:
                        if self.debug_frame_count < 90:
                            cv2.putText(frame, "GET READY...", (w//2-120, h//2-50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255,200,0), 3)
                            remaining = (90 - self.debug_frame_count) // 30
                            cv2.putText(frame, f"{remaining}s", (w//2-30, h//2+20), cv2.FONT_HERSHEY_SIMPLEX, 2, (255,200,0), 4)
                            self.stable_frames = 0
                            self.progress_bar['value'] = 0
                            self.progress_label.config(text="Preparing...")
                        else:
                            if self.last_face_position:
                                dist = np.hypot(face_center_x - self.last_face_position[0], face_center_y - self.last_face_position[1])
                                if dist < 20:
                                    self.stable_frames += 1
                                else:
                                    self.stable_frames = max(0, self.stable_frames - 2)
                            else:
                                self.stable_frames = 1

                            self.last_face_position = (face_center_x, face_center_y)
                            self.progress_bar['value'] = self.stable_frames
                            self.progress_label.config(text=f"{self.stable_frames}/{self.stability_threshold}",
                                fg=self.colors['accent_green'] if self.stable_frames >= self.stability_threshold else self.colors['accent_orange'])

                            if self.stable_frames >= self.stability_threshold and not self.is_capturing and not self.waiting_for_next_angle:
                                self.start_countdown(face_roi)
                    else:
                        if self.waiting_for_next_angle:
                            self.stable_frames = 0
                            self.progress_bar['value'] = 0
                            self.progress_label.config(text=f"0/{self.stability_threshold}")
                else:
                    cv2.putText(frame, "Face pose not detected", (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)
            else:
                cv2.putText(frame, "NO FACE DETECTED", (w//2-220, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0,0,255), 2)
                self.stable_frames = 0
                self.progress_bar['value'] = 0
                self.progress_label.config(text=f"0/{self.stability_threshold}")

            # Countdown overlay
            if self.countdown > 0:
                cv2.putText(frame, str(self.countdown), (w//2-60, h//2), cv2.FONT_HERSHEY_SIMPLEX, 4, (0,255,0), 10)

            # Display
            img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)).resize((640,480), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.camera_canvas.configure(image=photo, text="")
            self.camera_canvas.image = photo

        except Exception as e:
            if "list index out of range" not in str(e):
                print(f"❌ Preview error: {e}")

        if self.dialog.winfo_exists() and not self.registration_complete:
            self.dialog.after(30, self.update_camera_preview)
    
    def start_countdown(self, face_roi):
        if self.debug_frame_count < 90:
            return
        self.is_capturing = True
        self.countdown_active = True
        self.countdown = 3
        self.captured_face = face_roi
        self.speak("Three")
        self.dialog.after(1800, self.countdown_tick)
    
    def countdown_tick(self):
        self.countdown -= 1
        if self.countdown > 0:
            if self.countdown == 2:
                self.speak("Two")
            elif self.countdown == 1:
                self.speak("One")
            self.dialog.after(1500, self.countdown_tick)
        else:
            self.speak("Shoot")
            self.countdown_active = False
            self.capture_angle(self.captured_face)
    
    def capture_angle(self, face_roi):
        try:
            embedding_full = self.ai_processor.get_embedding(face_roi, extract_upper=False)
            if embedding_full is None:
                self.speak("Error")
                self.reset_capture()
                return
            
            embedding_upper = self.ai_processor.get_embedding(face_roi, extract_upper=True)
            if embedding_upper is None:
                embedding_upper = embedding_full
            
            self.captured_embeddings.append({'full': embedding_full, 'upper': embedding_upper})
            print(f"✓ Captured angle {self.current_angle_index + 1}/5")
            self.speak("Captured")
            
            self.current_angle_index += 1
            
            if self.current_angle_index < len(self.angles):
                self.waiting_for_next_angle = True
                self.reset_capture()
                self.dialog.after(3000, self.allow_next_angle)  # ← ĐỢI 3S
            else:
                self.speak("Complete")
                self.registration_complete = True
                self.finalize_registration()
        except Exception as e:
            print(f"❌ Capture error: {e}")
            self.reset_capture()
    
    def finalize_registration(self):
        try:
            full_embeddings = [item['full'] for item in self.captured_embeddings]
            combined_full = np.mean(full_embeddings, axis=0)
            norm = np.linalg.norm(combined_full)
            if norm > 0:
                combined_full = combined_full / norm
            
            upper_embeddings = [item['upper'] for item in self.captured_embeddings]
            combined_upper = np.mean(upper_embeddings, axis=0)
            norm_upper = np.linalg.norm(combined_upper)
            if norm_upper > 0:
                combined_upper = combined_upper / norm_upper
            
            face_vector_full_b64 = self.ai_processor.encode_vector_to_base64(combined_full)
            face_vector_upper_b64 = self.ai_processor.encode_vector_to_base64(combined_upper)
            
            if not face_vector_full_b64:
                messagebox.showerror("Error", "Cannot encode face vector!")
                return
            
            success = self.api_client.register_face_vector(self.employee_code, face_vector_full_b64, face_vector_upper_b64)
            
            if success:
                self.speak("Success")
                messagebox.showinfo("Success", f"✓ Face registered successfully!\n\nEmployee: {self.employee_code}\nAngles: 5\nMask support: Enabled")
                self.dialog.destroy()
            else:
                messagebox.showerror("Error", "Registration failed!")
        except Exception as e:
            print(f"❌ ERROR: {e}")
            messagebox.showerror("Error", f"Registration failed: {e}")
    
    def reset_capture(self):
        self.is_capturing = False
        self.stable_frames = 0
        self.last_face_position = None
        self.progress_bar['value'] = 0
        self.progress_label.config(text=f"0/{self.stability_threshold}")
        self.countdown = 0
        self.countdown_active = False
    
    def speak(self, text):
        """NON-BLOCKING TTS"""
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
        """ALLOW NEXT ANGLE"""
        self.waiting_for_next_angle = False
        self.update_instruction()  # ← Trigger UI + TTS update
    
    def close(self):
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