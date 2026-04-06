# Re-export from liveness package for backward compatibility
from .liveness import FastHybridLivenessTracker, _log, LOG_LEVEL, DEBUG_DISTANCE

# Keep old name for imports
__all__ = ["FastHybridLivenessTracker", "_log", "LOG_LEVEL", "DEBUG_DISTANCE"]
