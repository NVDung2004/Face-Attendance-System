"""
Fast Hybrid Liveness Detection Package
Multi-layer anti-spoofing with temporal consensus engine

Organized structure:
- liveness_config: All constants & thresholds
- liveness_utils: Logging & helper functions  
- liveness_detectors: Screen/scene change/flicker detection
- liveness_consensus: Temporal consensus decision engine
- liveness_tracker: Main FastHybridLivenessTracker class
"""

from .liveness_tracker import FastHybridLivenessTracker
from .liveness_utils import _log
from .liveness_config import (
    LOG_LEVEL, DEBUG_DISTANCE, FAKE_THRESHOLD_SCORE, FAKE_THRESHOLD_WITH_GLASSES,
    TEMPORAL_MIN_FRAMES, CONSENSUS_FAKE_RATIO_THRESHOLD
)

__version__ = "2.0.0"
__all__ = [
    "FastHybridLivenessTracker",
    "_log",
    "LOG_LEVEL",
    "DEBUG_DISTANCE",
    "FAKE_THRESHOLD_SCORE",
    "FAKE_THRESHOLD_WITH_GLASSES",
    "TEMPORAL_MIN_FRAMES",
    "CONSENSUS_FAKE_RATIO_THRESHOLD"
]
