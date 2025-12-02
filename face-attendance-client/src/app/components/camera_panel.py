
"""Camera display panel with stats and tips."""

import tkinter as tk
from PIL import Image, ImageTk
import cv2

class CameraPanelComponent:
    """Camera display panel with stats and tips"""
    
    def __init__(self, parent, colors):
        self.colors = colors
        self.setup_panel(parent)
    
    def setup_panel(self, parent):
        """Setup camera display panel"""
        # ==================== HEADER ====================
        header = tk.Frame(parent, bg=self.colors['bg_card'])
        header.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(
            header, 
            text="📹 LIVE CAMERA FEED", 
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg_card'], 
            fg=self.colors['text_primary']
        ).pack(side=tk.LEFT)
        
        # Stats frame (FPS, Detection count, etc.)
        self.stats_frame = tk.Frame(header, bg=self.colors['bg_card'])
        self.stats_frame.pack(side=tk.RIGHT)
        
        # FPS label
        self.fps_label = tk.Label(
            self.stats_frame,
            text="FPS: --",
            font=("Segoe UI", 9),
            bg=self.colors['bg_card'],
            fg=self.colors['text_secondary']
        )
        self.fps_label.pack(side=tk.LEFT, padx=5)
        
        # Detection count label
        self.detection_label = tk.Label(
            self.stats_frame,
            text="Detection: 0/5",
            font=("Segoe UI", 9),
            bg=self.colors['bg_card_light'],
            fg=self.colors['text_primary'],
            padx=8,
            pady=2
        )
        self.detection_label.pack(side=tk.LEFT, padx=5)
        
        # Cooldown label
        self.cooldown_label = tk.Label(
            self.stats_frame,
            text="Ready",
            font=("Segoe UI", 9),
            bg=self.colors['accent_green'],
            fg="white",
            padx=8,
            pady=2
        )
        self.cooldown_label.pack(side=tk.LEFT, padx=5)
        
        # ==================== CAMERA DISPLAY AREA ====================
        camera_frame = tk.Frame(parent, bg='black')
        camera_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Camera canvas - TỰ ĐỘNG FULL SIZE
        self.camera_canvas = tk.Label(
            camera_frame,
            bg='black',
            text="📷 Camera Ready\n\nPress 'Start Auto Check-in/out' to begin",
            font=("Segoe UI", 14),
            fg='white'
        )
        self.camera_canvas.pack(fill=tk.BOTH, expand=True)
        
        # ==================== TIPS PANEL ====================
        tips_frame = tk.Frame(parent, bg=self.colors['bg_card_light'])
        tips_frame.pack(fill=tk.X, padx=20, pady=(0, 15))
        
        tk.Label(
            tips_frame, 
            text="💡 Tips: Good lighting • Face camera directly • Stay still 1-2 seconds • Remove glasses if needed",
            font=("Segoe UI", 9),
            bg=self.colors['bg_card_light'], 
            fg=self.colors['text_secondary'],
            pady=8
        ).pack()
    
    def display_frame(self, frame):
        """Display camera frame with auto-scaling"""
        if frame is None:
            return
        
        try:
            # Get canvas size
            canvas_width = self.camera_canvas.winfo_width()
            canvas_height = self.camera_canvas.winfo_height()
            
            # Nếu canvas chưa render, dùng default
            if canvas_width <= 1:
                canvas_width = 640
                canvas_height = 480
            
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            
            # Calculate aspect ratio
            img_width, img_height = img.size
            scale = min(canvas_width/img_width, canvas_height/img_height)
            
            # Resize giữ tỷ lệ
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(image=img)
            
            # Update canvas
            self.camera_canvas.configure(image=photo, text="")
            self.camera_canvas.image = photo
            
        except Exception as e:
            print(f"❌ Display error: {e}")
    
    def update_stats(self, fps=None, detection_count=None, cooldown_remaining=None):
        """Update camera stats labels"""
        if fps is not None:
            self.fps_label.config(text=f"FPS: {fps:.1f}")
        
        if detection_count is not None:
            min_detections = 5  # Should be passed as parameter
            self.detection_label.config(
                text=f"Detection: {detection_count}/{min_detections}",
                bg=self.colors['accent_cyan'] if detection_count < min_detections else self.colors['accent_green']
            )
        
        if cooldown_remaining is not None:
            if cooldown_remaining > 0:
                self.cooldown_label.config(
                    text=f"Wait: {cooldown_remaining:.1f}s",
                    bg=self.colors['accent_orange'], fg="white"
                )
            else:
                self.cooldown_label.config(
                    text="Ready",
                    bg=self.colors['accent_green'], fg="white"
                )
    
    def reset_camera_display(self, message="📷 Camera stopped"):
        """Reset camera display to default state"""
        self.camera_canvas.config(
            image='', 
            text=f"{message}\n\nClick 'Start Auto Check-in/out' to resume"
        )
        
        # Reset stats
        self.fps_label.config(text="FPS: --")
        self.detection_label.config(text="Detection: 0/5", bg=self.colors['bg_card_light'])
        self.cooldown_label.config(text="Ready", bg=self.colors['accent_green'])