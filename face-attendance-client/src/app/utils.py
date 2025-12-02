 
"""Utility functions - UI helpers, audio, decorators."""

import tkinter as tk
from tkinter import ttk
import winsound
import time
from PIL import Image, ImageDraw, ImageTk

class UIHelpers:
    """Collection of UI helper methods"""
    
    @staticmethod
    def create_rounded_rectangle(canvas, x1, y1, x2, y2, radius=20, **kwargs):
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

    @staticmethod
    def create_logo(size=60):
        """Create modern logo"""
        try:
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
        except Exception as e:
            print(f"Error creating logo: {e}")
            return None
    
    @staticmethod
    def adjust_brightness(color, factor):
        """Adjust color brightness"""
        try:
            color = color.lstrip('#')
            r, g, b = tuple(int(color[i:i+2], 16) for i in (0, 2, 4))
            r = min(255, max(0, int(r * factor)))
            g = min(255, max(0, int(g * factor)))
            b = min(255, max(0, int(b * factor)))
            return f'#{r:02x}{g:02x}{b:02x}'
        except:
            return color

    @staticmethod
    def setup_ttk_styles(colors):
        """Setup ttk styles"""
        try:
            style = ttk.Style()
            style.theme_use('clam')
            
            # Configure custom styles
            style.configure('Dark.TFrame', background=colors['bg_dark'])
            style.configure('Card.TFrame', background=colors['bg_card'])
            style.configure('CardLight.TFrame', background=colors['bg_card_light'])
        except Exception as e:
            print(f"Error setting up TTK styles: {e}")

class AudioManager:
    """Audio feedback manager"""
    
    def __init__(self, enabled=True):
        self.enabled = enabled
    
    def play_success_beep(self):
        """Play success beep"""
        if self.enabled:
            try:
                winsound.Beep(1000, 200)
                time.sleep(0.1)
                winsound.Beep(1200, 200)
            except:
                pass
    
    def play_error_beep(self):
        """Play error beep"""
        if self.enabled:
            try:
                winsound.Beep(400, 300)
            except:
                pass