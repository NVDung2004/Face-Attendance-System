"""Face registration dialog with 5-angle capture - ENGLISH VERSION"""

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
    """Face registration with 5 angles and smart guidance"""
    
    def __init__(self, main_app, employee_code):
        self.main_app = main_app
        self.api_client = main_app.api_client
        self.colors = main_app.colors
        self.ai_processor = main_app.ai_processor
        self.camera_manager = main_app.camera_manager
        self.employee_code = employee_code
        # 5 angles with English instructions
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
        self.stability_threshold = 12
        self.stable_frames = 0
        self.last_face_position = None
        
        # Countdown
        self.countdown = 0
        self.countdown_active = False
        
        # State
        
        self.is_capturing = False
        self.last_instruction_time = 0
        
        # TTS setup
        self.tts = None
        self.use_gtts = False
        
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
        
        # ✅ Give first instruction
        self.dialog.after(500, self.update_instruction)
    
    def setup_ui(self):
        """Setup UI"""
        # Header
        header = tk.Frame(self.dialog, bg=self.colors['accent_blue'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="📸 Face Registration - 5-Angle Technology",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors['accent_blue'],
            fg="white"
        ).pack(pady=25)
        
        # Main content
        content = tk.Frame(self.dialog, bg=self.colors['bg_dark'])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left: Camera
        left_frame = tk.Frame(content, bg=self.colors['bg_card'])
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Camera header
        cam_header = tk.Frame(left_frame, bg=self.colors['bg_card'])
        cam_header.pack(fill=tk.X, pady=10, padx=10)
        
        tk.Label(
            cam_header,
            text="📹 Live Camera",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg_card'],
            fg=self.colors['text_primary']
        ).pack(side=tk.LEFT)
        
        # Angle indicator
        self.angle_indicator = tk.Label(
            cam_header,
            text="Angle 1/5",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['accent_green'],
            fg="white",
            padx=15,
            pady=5
        )
        self.angle_indicator.pack(side=tk.RIGHT)
        
        # Camera canvas
        self.camera_canvas = tk.Label(
            left_frame,
            bg='black',
            text="Starting camera...",
            font=("Segoe UI", 14),
            fg='white'
        )
        self.camera_canvas.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Progress bar
        progress_frame = tk.Frame(left_frame, bg=self.colors['bg_card'])
        progress_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(
            progress_frame,
            text="Stability:",
            font=("Segoe UI", 10),
            bg=self.colors['bg_card'],
            fg=self.colors['text_primary']
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            length=400,
            mode='determinate',
            maximum=self.stability_threshold
        )
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.progress_label = tk.Label(
            progress_frame,
            text="0/12",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['bg_card'],
            fg=self.colors['accent_cyan']
        )
        self.progress_label.pack(side=tk.LEFT, padx=(10, 0))
        
        # Right: Instructions
        right_frame = tk.Frame(content, bg=self.colors['bg_card'], width=350)
        right_frame.pack(side=tk.RIGHT, fill=tk.Y)
        right_frame.pack_propagate(False)
        
        # Employee info
        info_frame = tk.Frame(right_frame, bg=self.colors['bg_card_light'])
        info_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(
            info_frame,
            text="👤 Employee Information",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['bg_card_light'],
            fg=self.colors['text_primary']
        ).pack(pady=(10, 5))
        
        self.employee_label = tk.Label(
            info_frame,
            text=f"Code: {self.employee_code}",
            font=("Segoe UI", 10),
            bg=self.colors['bg_card_light'],
            fg=self.colors['text_secondary']
        )
        self.employee_label.pack(pady=(0, 10))
        
        # Current instruction
        inst_frame = tk.Frame(right_frame, bg=self.colors['accent_orange'])
        inst_frame.pack(fill=tk.X, padx=15, pady=15)
        
        self.instruction_label = tk.Label(
            inst_frame,
            text="Face forward",
            font=("Segoe UI", 14, "bold"),
            bg=self.colors['accent_orange'],
            fg="white",
            wraplength=300,
            justify=tk.CENTER,
            pady=20
        )
        self.instruction_label.pack(fill=tk.X)
        
        # Checklist
        angles_frame = tk.Frame(right_frame, bg=self.colors['bg_card'])
        angles_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(
            angles_frame,
            text="📋 Progress:",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['bg_card'],
            fg=self.colors['text_primary']
        ).pack(anchor="w", pady=(0, 10))
        
        self.angle_labels = []
        for i, (text, _, color) in enumerate(self.angles):
            label = tk.Label(
                angles_frame,
                text=f"○ {text}",
                font=("Segoe UI", 10),
                bg=self.colors['bg_card'],
                fg=self.colors['text_secondary'],
                anchor="w"
            )
            label.pack(fill=tk.X, pady=3)
            self.angle_labels.append(label)
        
        # Tips
        tips_frame = tk.Frame(right_frame, bg=self.colors['bg_card_light'])
        tips_frame.pack(fill=tk.X, padx=15, pady=15)
        
        tk.Label(
            tips_frame,
            text="💡 Tips:",
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['bg_card_light'],
            fg=self.colors['accent_blue']
        ).pack(anchor="w", padx=10, pady=(10, 5))
        
        tips = [
            "• Keep face inside green oval",
            "• Good lighting required",
            "• Stay still when bar fills",
            "• Auto capture after countdown",
        ]
        
        for tip in tips:
            tk.Label(
                tips_frame,
                text=tip,
                font=("Segoe UI", 9),
                bg=self.colors['bg_card_light'],
                fg=self.colors['text_secondary'],
                anchor="w"
            ).pack(anchor="w", padx=10, pady=2)
        
        tk.Label(
            tips_frame,
            text=" ",
            bg=self.colors['bg_card_light']
        ).pack(pady=5)
        
        # Cancel button
        tk.Button(
            right_frame,
            text="Cancel",
            command=self.close,
            bg=self.colors['bg_card_light'],
            fg=self.colors['text_primary'],
            font=("Segoe UI", 11),
            relief=tk.FLAT,
            cursor="hand2",
            pady=10
        ).pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=15)
    
    
    def update_instruction(self):
        """Update instruction for current angle"""
        text, desc, color = self.angles[self.current_angle_index]
        
        self.instruction_label.config(
            text=f"{text}\n{desc}",
            bg=color
        )
        
        self.angle_indicator.config(
            text=f"Angle {self.current_angle_index + 1}/5"
        )
        
        # Update checklist
        for i, label in enumerate(self.angle_labels):
            angle_text = self.angles[i][0]
            if i < self.current_angle_index:
                label.config(
                    text=f"✓ {angle_text}",
                    fg=self.colors['accent_green']
                )
            elif i == self.current_angle_index:
                label.config(
                    text=f"▶ {angle_text}",
                    fg=self.colors['accent_orange'],
                    font=("Segoe UI", 10, "bold")
                )
            else:
                label.config(
                    text=f"○ {angle_text}",
                    fg=self.colors['text_secondary'],
                    font=("Segoe UI", 10)
                )
        
        # Speak instruction
        self.speak(text)
    
    def start_camera_loop(self):
        """Start camera"""
        if not self.camera_manager.camera_running:
            if not self.camera_manager.start_camera():
                messagebox.showerror("Error", "Cannot start camera!")
                self.dialog.destroy()
                return
        
        self.update_camera_preview()
    def estimate_face_bbox_on_frame(self, frame, face_roi):
        """Estimate face bounding box position on full frame"""
        try:
            h, w = frame.shape[:2]
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces on full frame
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            detected_faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60))
            
            if len(detected_faces) > 0:
                # Return first detected face bbox
                x, y, fw, fh = detected_faces[0]
                return (x, y, fw, fh)
            
            # Fallback: assume face at center
            face_h, face_w = face_roi.shape[:2]
            return (w//2 - face_w//2, h//2 - face_h//2, face_w, face_h)
            
        except Exception as e:
            print(f"Face bbox error: {e}")
            face_h, face_w = face_roi.shape[:2]
            h, w = frame.shape[:2]
            return (w//2 - face_w//2, h//2 - face_h//2, face_w, face_h)
    def update_camera_preview(self):
        """Update camera preview with oval face mesh"""
        if not self.camera_manager.camera_running:
            return
        
        try:
            camera = self.camera_manager.camera
            if camera is None:
                return
            
            ret, frame = camera.read()
            if not ret:
                return
            
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            
            # Detect faces
            faces = self.ai_processor.detect_face(frame)
            
            current_time = time.time()
            
            if faces and not self.countdown_active:
                # Get first detected face
                face = faces[0]
                
                # ========== GET ACTUAL FACE POSITION ON FRAME ==========
                face_bbox = self.estimate_face_bbox_on_frame(frame, face)
                
                if face_bbox:
                    bbox_x, bbox_y, bbox_w, bbox_h = face_bbox
                    
                    # Calculate face center
                    face_center_x = bbox_x + bbox_w // 2
                    face_center_y = bbox_y + bbox_h // 2
                    
                    # Oval size (40% larger)
                    oval_w = int(bbox_w * 1.4)
                    oval_h = int(bbox_h * 1.6)
                    
                    # Draw main oval - FOLLOWS FACE
                    cv2.ellipse(
                        frame,
                        (face_center_x, face_center_y),
                        (oval_w // 2, oval_h // 2),
                        0, 0, 360,
                        (0, 255, 0), 3
                    )
                    
                    # Inner oval
                    cv2.ellipse(
                        frame,
                        (face_center_x, face_center_y),
                        (oval_w // 2 - 10, oval_h // 2 - 10),
                        0, 0, 360,
                        (100, 255, 100), 1
                    )
                    
                    # Corner marks
                    corner_len = 25
                    corner_offset = 40
                    
                    # Top
                    cv2.line(frame, (face_center_x - corner_offset, face_center_y - oval_h//2), 
                            (face_center_x - corner_offset, face_center_y - oval_h//2 + corner_len), (0, 255, 0), 2)
                    cv2.line(frame, (face_center_x + corner_offset, face_center_y - oval_h//2), 
                            (face_center_x + corner_offset, face_center_y - oval_h//2 + corner_len), (0, 255, 0), 2)
                    
                    # Bottom
                    cv2.line(frame, (face_center_x - corner_offset, face_center_y + oval_h//2), 
                            (face_center_x - corner_offset, face_center_y + oval_h//2 - corner_len), (0, 255, 0), 2)
                    cv2.line(frame, (face_center_x + corner_offset, face_center_y + oval_h//2), 
                            (face_center_x + corner_offset, face_center_y + oval_h//2 - corner_len), (0, 255, 0), 2)
                    
                    # Left/Right
                    cv2.line(frame, (face_center_x - oval_w//2, face_center_y - corner_offset), 
                            (face_center_x - oval_w//2 + corner_len, face_center_y - corner_offset), (0, 255, 0), 2)
                    cv2.line(frame, (face_center_x - oval_w//2, face_center_y + corner_offset), 
                            (face_center_x - oval_w//2 + corner_len, face_center_y + corner_offset), (0, 255, 0), 2)
                    cv2.line(frame, (face_center_x + oval_w//2, face_center_y - corner_offset), 
                            (face_center_x + oval_w//2 - corner_len, face_center_y - corner_offset), (0, 255, 0), 2)
                    cv2.line(frame, (face_center_x + oval_w//2, face_center_y + corner_offset), 
                            (face_center_x + oval_w//2 - corner_len, face_center_y + corner_offset), (0, 255, 0), 2)
                    
                    # Text
                    cv2.putText(
                        frame,
                        "Good! Stay still",
                        (face_center_x - 80, face_center_y - oval_h//2 - 15),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (0, 255, 0),
                        2,
                        cv2.LINE_AA
                    )
                    
                    # Stability check
                    if self.last_face_position is not None:
                        distance = np.sqrt(
                            (face_center_x - self.last_face_position[0])**2 +
                            (face_center_y - self.last_face_position[1])**2
                        )
                        
                        if distance < 15:
                            self.stable_frames += 1
                        else:
                            self.stable_frames = max(0, self.stable_frames - 2)
                    else:
                        self.stable_frames = 1
                    
                    self.last_face_position = (face_center_x, face_center_y)
                    
                    # Progress bar
                    self.progress_bar['value'] = self.stable_frames
                    self.progress_label.config(
                        text=f"{self.stable_frames}/{self.stability_threshold}",
                        fg=self.colors['accent_green'] if self.stable_frames >= self.stability_threshold else self.colors['accent_orange']
                    )
                    
                    # Start countdown
                    if self.stable_frames >= self.stability_threshold and not self.is_capturing:
                        self.start_countdown(face)
                
            elif not self.countdown_active:
                # Red oval - no face detected
                center_x = w // 2
                center_y = h // 2
                oval_w = int(w * 0.5)
                oval_h = int(h * 0.6)
                
                cv2.ellipse(
                    frame,
                    (center_x, center_y),
                    (oval_w // 2, oval_h // 2),
                    0, 0, 360,
                    (0, 0, 255), 3
                )
                
                # Warning text
                cv2.putText(
                    frame,
                    "No face detected",
                    (center_x - 100, center_y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 0, 255),
                    2,
                    cv2.LINE_AA
                )
                
                self.stable_frames = 0
                self.last_face_position = None
                self.progress_bar['value'] = 0
                self.progress_label.config(text="0/12", fg=self.colors['text_secondary'])
                
                # Remind every 3 seconds
                if current_time - self.last_instruction_time > 3:
                    angle_text = self.angles[self.current_angle_index][0]
                    self.speak(f"Please {angle_text.lower()}")
                    self.last_instruction_time = current_time
            
            # Countdown overlay
            if self.countdown > 0:
                center_x = w // 2
                center_y = h // 2
                
                # Number
                cv2.putText(
                    frame,
                    str(self.countdown),
                    (center_x - 40, center_y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    3,
                    (0, 255, 0),
                    8,
                    cv2.LINE_AA
                )
                
                # Text
                cv2.putText(
                    frame,
                    "FOCUS",
                    (center_x - 60, center_y + 60),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (255, 255, 0),
                    2,
                    cv2.LINE_AA
                )
            
            # Display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((640, 480), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image=img)
            
            self.camera_canvas.configure(image=photo, text="")
            self.camera_canvas.image = photo
            
        except Exception as e:
            print(f"Preview error: {e}")
        
        if self.dialog.winfo_exists():
            self.dialog.after(30, self.update_camera_preview)
    
    def start_countdown(self, face_roi):
        """Start 3s countdown"""
        self.is_capturing = True
        self.countdown_active = True
        self.countdown = 3
        self.captured_face = face_roi
        
        self.speak("Focus and hold. Three")
        self.dialog.after(1000, self.countdown_tick)
    
    def countdown_tick(self):
        """Countdown tick"""
        self.countdown -= 1
        
        if self.countdown > 0:
            if self.countdown == 2:
                self.speak("Two")
            elif self.countdown == 1:
                self.speak("One")
            
            self.dialog.after(1000, self.countdown_tick)
        else:
            self.speak("Shoot")
            self.countdown_active = False
            self.capture_angle(self.captured_face)
    
    def capture_angle(self, face_roi):
        """Capture current angle"""
        try:
            embedding = self.ai_processor.get_embedding(face_roi)
            
            if embedding is None:
                self.speak("Error. No face detected")
                messagebox.showerror("Error", "Cannot generate face vector!")
                self.reset_capture()
                return
            
            self.captured_embeddings.append(embedding)
            self.speak("Captured")
            
            self.current_angle_index += 1
            
            if self.current_angle_index < len(self.angles):
                self.dialog.after(1500, lambda: [
                    self.update_instruction(),
                    self.reset_capture()
                ])
            else:
                self.speak("All angles captured. Processing")
                self.finalize_registration()
            
        except Exception as e:
            messagebox.showerror("Error", f"Capture failed: {e}")
            self.reset_capture()
    
    def finalize_registration(self):
        """Combine and upload"""
        try:
            # Average all embeddings
            combined_embedding = np.mean(self.captured_embeddings, axis=0)
            
            # Normalize
            norm = np.linalg.norm(combined_embedding)
            if norm > 0:
                combined_embedding = combined_embedding / norm
            
            # Encode to base64
            face_vector_b64 = self.ai_processor.encode_vector_to_base64(combined_embedding)
            
            if not face_vector_b64:
                messagebox.showerror("Error", "Cannot encode vector!")
                return
            
            print(f"\n🔄 Starting registration for: {self.employee_code}")
            print(f"   Vector ready: {len(face_vector_b64)} chars")
            
            # GET TOKEN - CORRECT LOCATION
            token = None
            if hasattr(self.main_app, 'api_client'):
                if hasattr(self.main_app.api_client, 'access_token'):
                    token = self.main_app.api_client.access_token
            
            print(f"   Token available: {token is not None}")
            
            if not token:
                messagebox.showerror("Error", "Admin token not found! Please login again.")
                return
            
            # USE API CLIENT METHOD
            success = self.api_client.register_face_vector(
                self.employee_code,
                face_vector_b64
            )
            
            if success:
                self.speak("Registration successful")
                messagebox.showinfo(
                    "Success",
                    f"✓ Face registered successfully!\n\n"
                    f"Employee: {self.employee_code}\n"
                    f"Angles captured: 5\n"
                    f"You can now use face recognition."
                )
                self.dialog.destroy()
            else:
                self.speak("Upload failed")
                messagebox.showerror("Error", "Registration failed! Check logs for details.")
            
        except Exception as e:
            print(f"❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Error", f"Registration failed: {e}")
    
    
    def reset_capture(self):
        """Reset state"""
        self.is_capturing = False
        self.stable_frames = 0
        self.last_face_position = None
        self.progress_bar['value'] = 0
        self.progress_label.config(text="0/12")
        self.countdown = 0
        self.countdown_active = False
    
    def speak(self, text):
        """TTS"""
        def _speak():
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
                    
                    os.remove(temp_file)
                    
                elif self.tts:
                    self.tts.say(text)
                    self.tts.runAndWait()
            
            except Exception as e:
                print(f"TTS error: {e}")
        
        if self.use_gtts or self.tts:
            threading.Thread(target=_speak, daemon=True).start()
    
    def close(self):
        """Close dialog"""
        if len(self.captured_embeddings) > 0:
            if messagebox.askyesno("Confirm", "Cancel registration?\nCaptured data will be lost."):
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