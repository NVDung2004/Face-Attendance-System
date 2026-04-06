"""
Liveness Detection Utilities
Logging and helper functions
"""

from datetime import datetime
from .liveness_config import LOG_LEVELS, LOG_LEVEL, COLORS


def _log(level, tag, msg):
    """
    Format: [HH:MM:SS] [LEVEL] [TAG] message
    Clean format without spam icons
    """
    try:
        if LOG_LEVELS.get(level, 0) >= LOG_LEVELS.get(LOG_LEVEL, 20):
            timestamp = datetime.now().strftime("%H:%M:%S")
            color = COLORS.get(level, "")
            reset = COLORS["RESET"]
            
            # Format: [TIME] [LEVEL] tag: message
            print(f"{color}[{timestamp}] [{level:5}] {tag:12} | {msg}{reset}")
    except Exception as e:
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [ERROR] LOGGING      | {e}")


def _sigmoid(x):
    """Sigmoid function for smooth score normalization"""
    import numpy as np
    return 1 / (1 + np.exp(-x))
