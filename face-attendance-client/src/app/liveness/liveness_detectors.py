"""
Liveness Detection - Core Detection Methods
Screen-based fake detection, scene change detection, flicker detection
"""

import cv2
import numpy as np
from .liveness_utils import _log
from .liveness_config import (
    MOIRE_HARD_REJECT_THRESHOLD, HIGH_MOIRE_THRESHOLD, HIGH_MOIRE_COUNT_REJECT,
    SCENE_CHANGE_THRESHOLD, DEBUG_DISTANCE
)


def detect_glasses(face_roi, landmarks=None):
    """Detect if person is wearing glasses"""
    try:
        gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        h, w = gray.shape
        
        eye_region = gray[int(h*0.25):int(h*0.5), :]
        
        edges = cv2.Canny(eye_region, 100, 200)
        edge_density = np.sum(edges > 0) / edges.size
        
        bright_spots = np.sum(eye_region > 240) / eye_region.size
        
        left_half = eye_region[:, :w//2]
        right_half = cv2.flip(eye_region[:, w//2:], 1)
        
        if left_half.shape == right_half.shape:
            symmetry = np.corrcoef(left_half.flatten(), right_half.flatten())[0, 1]
        else:
            symmetry = 0
        
        glasses_score = 0
        if edge_density > 0.05:
            glasses_score += 0.4
        if bright_spots > 0.01:
            glasses_score += 0.3
        if symmetry > 0.7:
            glasses_score += 0.3
        
        has_glasses = glasses_score > 0.6
        
        if has_glasses:
            _log("INFO", "GLASSES", f"detected (confidence={glasses_score:.2f})")
        
        return has_glasses, glasses_score
        
    except Exception as e:
        _log("WARN", "GLASSES", f"error: {e}")
        return False, 0.0


def detect_scene_change(full_frame, last_scene_histogram):
    """
    Detect if scene has significantly changed (different person arrived).
    This allows real user B to check-in after attacker A triggered block.
    
    Returns: True if scene changed significantly, False otherwise
    """
    if full_frame is None or full_frame.size == 0:
        return False
    
    if last_scene_histogram is None:
        return False  # No reference scene stored
    
    try:
        gray = cv2.cvtColor(full_frame, cv2.COLOR_BGR2GRAY)
        current_hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        current_hist = current_hist.flatten() / current_hist.sum()
        
        # Compare with stored scene histogram
        correlation = cv2.compareHist(
            last_scene_histogram.astype(np.float32),
            current_hist.astype(np.float32),
            cv2.HISTCMP_CORREL
        )
        
        # If correlation is low, scene has changed (different person/environment)
        scene_changed = correlation < SCENE_CHANGE_THRESHOLD
        
        if scene_changed:
            _log("INFO", "SCENE_CHANGE", f"Scene changed (correlation={correlation:.3f} < {SCENE_CHANGE_THRESHOLD}) - Different person detected")
        
        return scene_changed
        
    except Exception as e:
        _log("DEBUG", "SCENE", f"Scene detection error: {e}")
        return False


def store_scene_histogram(full_frame):
    """Store current scene histogram when triggering block."""
    if full_frame is None or full_frame.size == 0:
        return None
    
    try:
        gray = cv2.cvtColor(full_frame, cv2.COLOR_BGR2GRAY)
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        return hist.flatten() / hist.sum()
    except:
        return None


def is_screen_based_fake(layer_scores):
    """
    Detect screen/photo replay signature - OPTIMIZED LOGIC
    
    RULE VÀNG: 1 lần screen-replay rõ ràng → khóa session
    
    Real face CANNOT produce:
    - Moire (7+) + Screen_border (7+) = LCD screen artifact signature
    - Reflection (7+) + Moire (7+) = light reflection + screen pattern  
    - Moire + Zero_flicker + Histogram_static = Triple combo (chết 100%)
    
    Người thật không bao giờ hội đủ các combo này.
    """
    refl = layer_scores.get('reflection', 0)
    moire = layer_scores.get('moire', 0)
    border = layer_scores.get('screen_border', 0)
    hist_static = layer_scores.get('histogram_static', 0)
    flicker = layer_scores.get('flicker', 0)
    
    # === PATTERN 1: Moire + Border >= 7 each (PRIMARY RULE) ===
    # LCD screen produces both moire pattern AND uniform border
    # Threshold lowered from 8 to 7 per expert advice
    moire_border = (moire >= 7 and border >= 7)
    
    # === PATTERN 2: Reflection + Moire >= 7 each ===
    # Light reflecting off screen + LCD pattern
    refl_moire = (refl >= 7 and moire >= 7)
    
    # === PATTERN 3: COMBO - Moire + Flicker_zero + Hist_static ===
    # Triple combo: người thật KHÔNG BAO GIỜ hội đủ 3 cái này
    # Video replay rất hay hội đủ
    triple_combo = (moire >= 6 and flicker >= 10 and hist_static >= 5)
    
    # === PATTERN 4: High moire alone (>= 8) ===
    # Very high moire is always LCD
    high_moire = (moire >= 8)
    
    is_screen_fake = moire_border or refl_moire or triple_combo or high_moire
    
    if is_screen_fake:
        reason = ""
        if moire_border:
            reason = "Moire+Border"
        elif refl_moire:
            reason = "Reflection+Moire"
        elif triple_combo:
            reason = "Triple-Combo(Moire+Flicker+Hist)"
        else:
            reason = "High-Moire"
        _log("ERROR", "SCREEN_FAKE", f"DETECTED: {reason} (refl={refl}, moire={moire}, border={border}, flicker={flicker}, hist={hist_static})")
    
    return is_screen_fake
