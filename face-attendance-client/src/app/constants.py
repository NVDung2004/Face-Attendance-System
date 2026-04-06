"""Modern Clean Theme - Professional Dark UI"""

class AppColors:
    """Modern Dark Theme - Clean, professional, balanced"""
    
    @classmethod
    def get_colors(cls):
        return {
            'bg_dark': '#1c2128',
            'bg_primary': '#22272e',
            'bg_card': '#2d333b',
            'bg_card_light': '#373e47',
            'bg_card_hover': '#444c56',
            'bg_input': '#22272e',
            
            'accent_blue': '#58a6ff',
            'accent_green': '#3fb950',
            'accent_red': '#f85149',
            'accent_orange': '#d29922',
            'accent_cyan': '#39d353',
            'accent_purple': '#a371f7',
            'accent_hover': '#4990e2',
            
            'text_primary': '#f0f6fc',
            'text_secondary': '#8b949e',
            'text_muted': '#6e7681',
            'text_disabled': '#484f58',
            
            'border': '#30363d',
            'border_light': '#3d444d',
            'border_focus': '#58a6ff',
            'divider': '#21262d',
            
            # Status Colors
            'success': '#3fb950',
            'success_bg': '#1b2e1f',
            'warning': '#d29922',
            'warning_bg': '#2e291a',
            'error': '#f85149',
            'error_bg': '#2e1b1b',
            'info': '#58a6ff',
            'info_bg': '#1a2433',
            
            # Button
            'btn_primary_bg': '#238636',
            'btn_primary_hover': '#2ea043',
            'btn_secondary_bg': '#373e47',
            'btn_secondary_hover': '#444c56',
            'btn_ghost_bg': 'transparent',
            'btn_ghost_hover': '#30363d',
        }


class AppConfig:
    """Application configuration constants"""
    
    COOLDOWN_DURATION = 4
    MIN_STABLE_DETECTIONS = 5
    PROCESS_EVERY_N_FRAMES = 3
    
    CAMERA_WIDTH = 1280
    CAMERA_HEIGHT = 720
    CAMERA_FPS = 30
    
    REGISTRATION_PHOTOS = 5
    MIN_FACE_SIZE = 100
    MAX_FACE_SIZE = 400
    MIN_BRIGHTNESS = 60
    MAX_BRIGHTNESS = 200
    
    WINDOW_WIDTH = 1800
    WINDOW_HEIGHT = 1050
    MIN_WINDOW_WIDTH = 1400
    MIN_WINDOW_HEIGHT = 800
    
    SIDEBAR_WIDTH = 320
    ANIMATION_DURATION = 200
    CORNER_RADIUS = 8
    BUTTON_HEIGHT = 42
    INPUT_HEIGHT = 40
