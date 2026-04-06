"""
Liveness Detection - Temporal Consensus Decision Engine
Makes decisions based on accumulated temporal window data
"""

import numpy as np
import cv2
from .liveness_utils import _log
from .liveness_config import (
    CONSENSUS_LCD_THRESHOLD, CONSENSUS_PAUSED_THRESHOLD, CONSENSUS_ZERO_FLICKER_THRESHOLD,
    CONSENSUS_FAKE_RATIO_THRESHOLD, CONSENSUS_REAL_CONF_THRESHOLD, CONSENSUS_MOIRE_STD_MIN,
    TEMPORAL_MIN_FRAMES, FAKE_THRESHOLD_SCORE, FAKE_THRESHOLD_WITH_GLASSES, DEBUG_DISTANCE
)


def temporal_consensus_decision(tracker_state):
    """
    Make consensus decision based on temporal window data.
    
    Args:
        tracker_state: Dict with temporal data and thresholds
    
    Returns: ('real', confidence) or ('fake', reason) or ('uncertain', None)
    """
    n_frames = len(tracker_state['temporal_ai_label'])
    suspicion_score = tracker_state['suspicion_score']
    has_glasses = tracker_state['has_glasses']
    temporal_moire = tracker_state['temporal_moire']
    temporal_bright_diff = tracker_state['temporal_bright_diff']
    temporal_ai_conf = tracker_state['temporal_ai_conf']
    temporal_ai_label = tracker_state['temporal_ai_label']
    temporal_lcd_count = tracker_state['temporal_lcd_count']
    temporal_paused_count = tracker_state['temporal_paused_count']
    temporal_zero_flicker_count = tracker_state['temporal_zero_flicker_count']
    
    # === EARLY HARD BLOCKS (don't need minimum frames) ===
    # These patterns are so reliable that even 1-2 detections = fake
    
    # 1. LCD screen detected - VERY reliable, 1 detection = fake
    if temporal_lcd_count >= CONSENSUS_LCD_THRESHOLD:
        _log("WARN", "TEMPORAL", f"LCD detected {temporal_lcd_count}x - BLOCKING")
        return 'fake', f"LCD screen ({temporal_lcd_count}x)"
    
    # 2. Paused video replay - 2 detections = fake
    if temporal_paused_count >= CONSENSUS_PAUSED_THRESHOLD:
        _log("WARN", "TEMPORAL", f"Paused replay detected {temporal_paused_count}x - BLOCKING")
        return 'fake', f"Paused replay ({temporal_paused_count}x)"
    
    # Need minimum frames for other decisions
    if n_frames < TEMPORAL_MIN_FRAMES:
        return 'uncertain', f"Need {TEMPORAL_MIN_FRAMES - n_frames} more frames"
    
    # === HARD BLOCKS (need minimum frames for accuracy) ===
    
    # 3. Too many zero-flicker frames (static video)
    if temporal_zero_flicker_count >= CONSENSUS_ZERO_FLICKER_THRESHOLD:
        _log("WARN", "TEMPORAL", f"Zero-flicker {temporal_zero_flicker_count}x - BLOCKING")
        return 'fake', f"Static video ({temporal_zero_flicker_count} zero-flicker)"
    
    # === CONSENSUS VOTING ===
    
    # Calculate fake ratio
    fake_count = sum(1 for label in temporal_ai_label if label == 'fake')
    real_count = sum(1 for label in temporal_ai_label if label == 'real')
    fake_ratio = fake_count / n_frames if n_frames > 0 else 0
    
    # Calculate AI confidence mean (only for real labels)
    real_confs = [conf for conf, label in zip(temporal_ai_conf, temporal_ai_label) if label == 'real']
    ai_mean_conf = np.mean(real_confs) if real_confs else 0.0
    
    # Calculate moire variance (real face has natural variation)
    moire_std = np.std(list(temporal_moire)) if len(temporal_moire) > 5 else 0.0
    
    # Calculate bright_diff variance (iPhone ProMotion detection)
    bright_diff_var = np.var(list(temporal_bright_diff)) if len(temporal_bright_diff) > 5 else 0.0
    
    # Debug output
    _log("DEBUG", "CONSENSUS", f"n={n_frames} fake_ratio={fake_ratio:.2f} ai_mean={ai_mean_conf:.3f} moire_std={moire_std:.2f} bright_var={bright_diff_var:.1f}")
    
    # === LOW SCORE BYPASS (MASK/LIGHTING ISSUE) ===
    # If suspicion_score is consistently LOW (< 15), the person is likely REAL
    # AI model may false-positive on masks, glasses, lighting
    # Trust the multi-layer score over single AI model
    # BUT: Only if NO video replay patterns detected!
    current_threshold = FAKE_THRESHOLD_WITH_GLASSES if has_glasses else FAKE_THRESHOLD_SCORE
    
    # Check for video replay patterns FIRST
    has_zero_flicker = temporal_zero_flicker_count >= 4  # >= 4 = suspicious
    has_paused = temporal_paused_count >= 1  # Any paused = suspicious
    has_lcd = temporal_lcd_count >= 1  # Any LCD = suspicious
    has_video_patterns = has_zero_flicker or has_paused or has_lcd
    
    # If score is low (< 60% of threshold) and we have enough frames, ACCEPT
    # This handles: masks, unusual lighting, AI model weakness
    # BUT NOT video replay (which can also have low score)
    if suspicion_score < current_threshold * 0.6:  # Score < 14.4 (for 24) or < 18 (for 30)
        if has_video_patterns:
            # Video replay detected! Don't trust low score
            _log("WARN", "REJECT", f"Video patterns detected despite low score (zero={temporal_zero_flicker_count}, paused={temporal_paused_count}, lcd={temporal_lcd_count})")
            return 'fake', f"Video replay (low score but has patterns)"
        else:
            _log("SUCCESS", "ACCEPT", f"Low score bypass: score={suspicion_score}/{current_threshold} (AI may false-positive on mask/lighting)")
            return 'real', 0.95
    
    # 4. High fake ratio = reject (but only if score is also concerning)
    # IMPORTANT: If score is low-medium, don't trust AI fake_ratio alone
    # BUT: Do NOT override if video replay patterns detected!
    if fake_ratio >= CONSENSUS_FAKE_RATIO_THRESHOLD:
        # Only reject if score is also high (> 70% threshold)
        if suspicion_score >= current_threshold * 0.7:
            _log("WARN", "REJECT", f"High fake ratio {fake_ratio:.2f} + high score {suspicion_score}")
            return 'fake', f"Fake ratio {fake_ratio:.1%}"
        else:
            # Use has_video_patterns already calculated above
            if has_video_patterns:
                # Video replay detected! Do NOT override - trust AI
                _log("WARN", "REJECT", f"AI fake ({fake_ratio:.0%}) + video patterns (zero={temporal_zero_flicker_count}, paused={temporal_paused_count}, lcd={temporal_lcd_count})")
                return 'fake', f"Video replay detected (AI={fake_ratio:.0%})"
            else:
                # No video patterns - safe to trust low score (mask/lighting issue)
                _log("INFO", "OVERRIDE", f"AI says fake ({fake_ratio:.0%}) but score low ({suspicion_score}/{current_threshold}) & no video patterns - trusting score")
    
    # 5. Very low moire variance + low bright variance = suspicious (too stable for real face)
    if moire_std < CONSENSUS_MOIRE_STD_MIN and bright_diff_var < 5.0 and fake_ratio > 0.2:
        _log("WARN", "SUSPEND", f"Low variance (moire_std={moire_std:.2f}, bright_var={bright_diff_var:.1f})")
        return 'uncertain', "Low temporal variance"
    
    # 6. Good AI confidence + enough real frames + some natural variance = ACCEPT
    # BUT: Block if video patterns detected regardless of AI confidence
    if ai_mean_conf >= CONSENSUS_REAL_CONF_THRESHOLD and real_count >= n_frames * 0.6:
        # Additional check: should have some natural variation
        if moire_std >= 1.0 or bright_diff_var >= 3.0:
            if has_video_patterns:
                _log("WARN", "REJECT", f"AI looks real but video patterns detected (zero={temporal_zero_flicker_count})")
                return 'fake', "Video patterns override AI"
            _log("SUCCESS", "ACCEPT", f"ai_mean={ai_mean_conf:.3f}, real_count={real_count}/{n_frames}")
            return 'real', ai_mean_conf
    
    # 7. If we have enough data but uncertain, check if mostly real
    if real_count >= n_frames * 0.7 and ai_mean_conf >= 0.88:
        if has_video_patterns:
            _log("WARN", "REJECT", f"Borderline real but video patterns detected")
            return 'fake', "Video patterns override borderline"
        _log("SUCCESS", "ACCEPT", f"(borderline) real={real_count}/{n_frames}, conf={ai_mean_conf:.3f}")
        return 'real', ai_mean_conf
    
    # 8. FALLBACK: If score is medium-low (< 80% threshold) and has natural variance, ACCEPT
    # This catches cases where AI is uncertain but multi-layer says OK
    # BUT NOT if video patterns detected
    if suspicion_score < current_threshold * 0.8 and (moire_std >= 1.0 or bright_diff_var >= 3.0):
        if has_video_patterns:
            _log("WARN", "REJECT", f"Fallback blocked by video patterns")
            return 'fake', "Video patterns override fallback"
        _log("SUCCESS", "ACCEPT", f"(fallback) score={suspicion_score}/{current_threshold}, variance OK")
        return 'real', 0.90
    
    return 'uncertain', "Need more data"
