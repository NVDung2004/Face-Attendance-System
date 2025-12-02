"""Constants and configuration for Face Attendance System."""

class AppColors:
    """Application color scheme - Modern dark theme"""
    
    @classmethod
    def get_colors(cls):
        return {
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
            'accent_gray': '#6b7280',
        }

class AppConfig:
    """Application configuration constants"""
    
    # Processing settings
    COOLDOWN_DURATION = 4
    MIN_STABLE_DETECTIONS = 5
    PROCESS_EVERY_N_FRAMES = 3
    
    # Camera settings
    CAMERA_WIDTH = 1280
    CAMERA_HEIGHT = 720
    CAMERA_FPS = 30
    
    # Face registration
    REGISTRATION_PHOTOS = 5
    MIN_FACE_SIZE = 100
    MAX_FACE_SIZE = 400
    MIN_BRIGHTNESS = 60
    MAX_BRIGHTNESS = 200
    
    # Window settings
    WINDOW_WIDTH = 1700
    WINDOW_HEIGHT = 1000
    MIN_WINDOW_WIDTH = 1400
    MIN_WINDOW_HEIGHT = 800