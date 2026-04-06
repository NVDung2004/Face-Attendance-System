"""
Fast Hybrid Liveness Tracker - Main Class
Multi-layer anti-spoofing detection with temporal consensus engine
"""

import cv2
import numpy as np
import time
from collections import deque
from .liveness_utils import _log
from .liveness_config import *
from .liveness_detectors import detect_glasses, detect_scene_change, store_scene_histogram, is_screen_based_fake
from .liveness_consensus import temporal_consensus_decision


class FastHybridLivenessTracker:
    def __init__(self):
        self.REQUIRED_CONSECUTIVE_BASE = 2
        self.consecutive_real_count = 0
        
        # Fake detection thresholds
        self.FAKE_THRESHOLD_SCORE = FAKE_THRESHOLD_SCORE
        self.FAKE_THRESHOLD_WITH_GLASSES = FAKE_THRESHOLD_WITH_GLASSES
        
        self.MIN_CONTRAST_STD = MIN_CONTRAST_STD
        self.CONTRAST_WEIGHT = CONTRAST_WEIGHT
        
        self.MAX_BRIGHT_PIXEL_RATIO = MAX_BRIGHT_PIXEL_RATIO
        self.BRIGHT_THRESHOLD = BRIGHT_THRESHOLD
        self.REFLECTION_WEIGHT = REFLECTION_WEIGHT
        
        self.MAX_EDGE_SHARPNESS = MAX_EDGE_SHARPNESS
        self.EDGE_WEIGHT = EDGE_WEIGHT
        
        self.MIN_HIGH_FREQ_ENERGY = MIN_HIGH_FREQ_ENERGY
        self.TEXTURE_WEIGHT = TEXTURE_WEIGHT
        
        self.MAX_BLUE_CHANNEL = MAX_BLUE_CHANNEL
        self.COLOR_WEIGHT = COLOR_WEIGHT
        
        self.brightness_history = deque(maxlen=15)
        self.MAX_BRIGHTNESS_STABILITY = MAX_BRIGHTNESS_STABILITY
        self.TEMPORAL_WEIGHT = TEMPORAL_WEIGHT
        
        # MOIRE detection
        self.MOIRE_WEIGHT = MOIRE_WEIGHT
        self.MOIRE_WEIGHT_WITH_GLASSES = MOIRE_WEIGHT_WITH_GLASSES
        self.MOIRE_THRESHOLD = MOIRE_THRESHOLD
        self.MOIRE_HARD_REJECT_THRESHOLD = MOIRE_HARD_REJECT_THRESHOLD
        
        self.flicker_history = deque(maxlen=10)
        self.MAX_FLICKER_VARIANCE = MAX_FLICKER_VARIANCE
        self.FLICKER_WEIGHT = FLICKER_WEIGHT
        
        # MOIRE pattern tracking
        self.high_moire_count = 0
        self.HIGH_MOIRE_THRESHOLD = HIGH_MOIRE_THRESHOLD
        self.HIGH_MOIRE_COUNT_REJECT = HIGH_MOIRE_COUNT_REJECT
        
        self.FULL_FRAME_SCREEN_WEIGHT = FULL_FRAME_SCREEN_WEIGHT
        self.FULL_FRAME_UNIFORMITY_WEIGHT = FULL_FRAME_UNIFORMITY_WEIGHT
        self.SCREEN_REFRESH_WEIGHT = SCREEN_REFRESH_WEIGHT
        
        self.CORNER_STD_THRESHOLD = CORNER_STD_THRESHOLD
        self.GRID_VARIANCE_THRESHOLD = GRID_VARIANCE_THRESHOLD
        self.SIMILARITY_THRESHOLD = SIMILARITY_THRESHOLD
        
        self.MAX_FACE_RATIO = MAX_FACE_RATIO
        self.FACE_SIZE_WEIGHT = FACE_SIZE_WEIGHT
        
        # Temporal states
        self.start_time = None
        self.liveness_complete = False
        self.ai_pass = False
        self.last_face_center = None
        self.moire_hard_reject = False
        self.reject_reason = None
        self.reject_details = ""
        self.suspicion_score = 0
        self.layer_scores = {}
        
        self.full_frame_history = deque(maxlen=5)
        self.grace_period_active = False
        self.grace_period_end = 0
        
        # SECURITY: Hard fake blocking
        self.hard_fake_timestamp = 0
        self.hard_fake_block_duration = HARD_FAKE_BLOCK_DURATION
        self.hard_fake_details = ""
        
        # SCENE CHANGE DETECTION
        self.last_scene_histogram = None
        self.SCENE_CHANGE_THRESHOLD = SCENE_CHANGE_THRESHOLD
        
        # LOG RATE LIMITING
        self.last_blocked_log_time = 0
        self.BLOCKED_LOG_INTERVAL = BLOCKED_LOG_INTERVAL
        
        # FAKE CREDIT ACCUMULATOR
        self.fake_credit = 0.0
        self.FAKE_CREDIT_DECAY = FAKE_CREDIT_DECAY
        self.FAKE_CREDIT_HARD_LIMIT = FAKE_CREDIT_HARD_LIMIT
        self.FAKE_CREDIT_ACCUMULATE_WEIGHT = FAKE_CREDIT_ACCUMULATE_WEIGHT
        
        self.has_glasses = False
        self.glasses_confidence = 0.0
        
        self.position_history = deque(maxlen=10)
        self.MAX_POSITION_DRIFT = MAX_POSITION_DRIFT
        self.histogram_history = deque(maxlen=8)
        self.MAX_HISTOGRAM_SIMILARITY = MAX_HISTOGRAM_SIMILARITY
        
        self.AI_CHECK_FREQUENCY = AI_CHECK_FREQUENCY
        self.AI_CONFIDENCE_THRESHOLD = AI_CONFIDENCE_THRESHOLD
        self.AI_GAP_THRESHOLD = AI_GAP_THRESHOLD
        self.AI_REQUIRED_PASSES = AI_REQUIRED_PASSES
        self.ai_pass_count = 0
        self.consecutive_fake_count = 0
        self.FAKE_HARD_BLOCK_THRESHOLD = FAKE_HARD_BLOCK_THRESHOLD
        self.fake_hard_block = False
        self.fake_block_time = 0
        self.FAKE_BLOCK_DURATION = FAKE_BLOCK_DURATION
        
        # ========== TEMPORAL WINDOW ENGINE ==========
        self.TEMPORAL_WINDOW_SIZE = TEMPORAL_WINDOW_SIZE
        self.TEMPORAL_MIN_FRAMES = TEMPORAL_MIN_FRAMES
        
        # Temporal data collectors
        self.temporal_moire = deque(maxlen=self.TEMPORAL_WINDOW_SIZE)
        self.temporal_bright_diff = deque(maxlen=self.TEMPORAL_WINDOW_SIZE)
        self.temporal_std_diff = deque(maxlen=self.TEMPORAL_WINDOW_SIZE)
        self.temporal_ai_conf = deque(maxlen=self.TEMPORAL_WINDOW_SIZE)
        self.temporal_ai_label = deque(maxlen=self.TEMPORAL_WINDOW_SIZE)
        self.temporal_paused_count = 0
        self.temporal_lcd_count = 0
        self.temporal_zero_flicker_count = 0
        
        # Consensus thresholds
        self.CONSENSUS_PAUSED_THRESHOLD = CONSENSUS_PAUSED_THRESHOLD
        self.CONSENSUS_LCD_THRESHOLD = CONSENSUS_LCD_THRESHOLD
        self.CONSENSUS_ZERO_FLICKER_THRESHOLD = CONSENSUS_ZERO_FLICKER_THRESHOLD
        self.CONSENSUS_FAKE_RATIO_THRESHOLD = CONSENSUS_FAKE_RATIO_THRESHOLD
        self.CONSENSUS_REAL_CONF_THRESHOLD = CONSENSUS_REAL_CONF_THRESHOLD
        self.CONSENSUS_MOIRE_STD_MIN = CONSENSUS_MOIRE_STD_MIN
        
        self.temporal_decision_made = False
        self.temporal_result = None
        
        # For passing data to consensus function
        self._last_moire_value = 0.0

    def reset(self):
        """Reset toàn bộ trạng thái cho mặt mới"""
        self.start_time = None
        self.liveness_complete = False
        self.ai_pass = False
        self.consecutive_real_count = 0
        self.last_face_center = None
        self.moire_hard_reject = False
        self.reject_reason = None
        self.reject_details = ""
        self.suspicion_score = 0
        self.layer_scores = {}
        self.brightness_history.clear()
        self.flicker_history.clear()
        self.full_frame_history.clear()
        self.grace_period_active = False
        self.grace_period_end = 0
        self.has_glasses = False
        self.glasses_confidence = 0.0
        self.position_history.clear()
        self.histogram_history.clear()
        self.ai_pass_count = 0
        self.consecutive_fake_count = 0
        self.high_moire_count = 0
        
        # Reset temporal window
        self.temporal_moire.clear()
        self.temporal_bright_diff.clear()
        self.temporal_std_diff.clear()
        self.temporal_ai_conf.clear()
        self.temporal_ai_label.clear()
        self.temporal_paused_count = 0
        self.temporal_lcd_count = 0
        self.temporal_zero_flicker_count = 0
        self.temporal_decision_made = False
        self.temporal_result = None
        
        # Decay fake_credit on reset
        self.fake_credit *= 0.5

    def reset_session(self):
        """Reset everything when camera restarts."""
        self.reset()
        # Also clear hard fake block on camera restart
        self.hard_fake_timestamp = 0
        self.hard_fake_details = ""
        self.fake_credit = 0.0
        _log("INFO", "RESTART", "Camera restarted - all blocks cleared")

    def start(self):
        if self.start_time is None:
            self.start_time = time.time()

    def update(self, face_roi, landmarks=None, face_bbox=None, ai_processor=None, full_frame=None):
        """Main liveness check update function"""
        if self.start_time is None:
            self.start()
        
        current_time = time.time()
        
        # HARD FAKE BLOCK - Time-limited (15 seconds), with scene change auto-reset
        if self.hard_fake_timestamp > 0:
            elapsed = current_time - self.hard_fake_timestamp
            remaining = self.hard_fake_block_duration - elapsed
            
            # Check for scene change - allows real user B after attacker A
            if full_frame is not None and detect_scene_change(full_frame, self.last_scene_histogram):
                _log("INFO", "SCENE_RESET", "Scene changed - Block cleared for new person")
                self.hard_fake_timestamp = 0
                self.hard_fake_details = ""
                self.last_scene_histogram = None
                self.fake_credit = 0  # Also reset credit for new person
                # IMPORTANT: Reset temporal window for new person!
                self.temporal_ai_label.clear()
                self.temporal_ai_conf.clear()
                self.temporal_moire.clear()
                self.temporal_bright_diff.clear()
                self.temporal_lcd_count = 0
                self.temporal_paused_count = 0
                self.temporal_zero_flicker_count = 0
                # Continue to normal processing
            elif elapsed < self.hard_fake_block_duration:
                # Block still active - SKIP ALL PROCESSING (save CPU)
                # Only log every 2 seconds to prevent spam
                if current_time - self.last_blocked_log_time >= self.BLOCKED_LOG_INTERVAL:
                    _log("WARN", "BLOCKED", f"Wait {remaining:.0f}s or change scene: {self.hard_fake_details}")
                    self.last_blocked_log_time = current_time
                # Sleep briefly to reduce CPU usage
                time.sleep(0.1)
                return False
            else:
                # Block expired - clear and allow new detection
                _log("INFO", "UNBLOCK", "Block expired - ready for new detection")
                self.hard_fake_timestamp = 0
                self.hard_fake_details = ""
                self.last_scene_histogram = None
                # Reset temporal window when block expires
                self.temporal_ai_label.clear()
                self.temporal_ai_conf.clear()
                self.temporal_moire.clear()
                self.temporal_bright_diff.clear()
                self.temporal_lcd_count = 0
                self.temporal_paused_count = 0
                self.temporal_zero_flicker_count = 0
        
        if self.grace_period_active:
            if current_time < self.grace_period_end:
                return False
            else:
                _log("INFO", "GRACE", "Grace period ended - Ready for detection")
                self.grace_period_active = False
        
        if current_time - self.start_time < 0.1:
            return False
        if self.is_timeout():
            return False
        if face_roi.size == 0:
            return False

        # === LAYER DETECTION ===
        self.suspicion_score = 0
        self.layer_scores = {}
        
        gray_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        
        self.has_glasses, self.glasses_confidence = detect_glasses(face_roi, landmarks)
        
        current_threshold = (self.FAKE_THRESHOLD_WITH_GLASSES if self.has_glasses 
                           else self.FAKE_THRESHOLD_SCORE)

        # === LAYER 1: CONTRAST ===
        contrast_std = np.std(gray_face)
        if contrast_std < self.MIN_CONTRAST_STD:
            score = int((self.MIN_CONTRAST_STD - contrast_std) / self.MIN_CONTRAST_STD * self.CONTRAST_WEIGHT)
            self.suspicion_score += score
            self.layer_scores['contrast'] = score

        # === LAYER 2: REFLECTION ===
        bright_pixels = np.sum(gray_face > self.BRIGHT_THRESHOLD)
        total_pixels = gray_face.size
        bright_ratio = bright_pixels / total_pixels
        
        if bright_ratio > self.MAX_BRIGHT_PIXEL_RATIO:
            score = int((bright_ratio - self.MAX_BRIGHT_PIXEL_RATIO) * 200)
            score = min(score, self.REFLECTION_WEIGHT)
            self.suspicion_score += score
            self.layer_scores['reflection'] = score

        # === LAYER 3: EDGES ===
        edges = cv2.Canny(gray_face, 100, 200)
        edge_density = np.sum(edges > 0) / edges.size * 1000
        
        if edge_density > self.MAX_EDGE_SHARPNESS:
            score = int((edge_density - self.MAX_EDGE_SHARPNESS) / 40)
            score = min(score, self.EDGE_WEIGHT)
            self.suspicion_score += score
            self.layer_scores['edges'] = score

        # === LAYER 4: TEXTURE (FFT) ===
        try:
            f_transform = np.fft.fft2(gray_face)
            f_shift = np.fft.fftshift(f_transform)
            magnitude = np.abs(f_shift)
            
            h, w = magnitude.shape
            center_h, center_w = h // 2, w // 2
            high_freq_region = magnitude[0:center_h//2, 0:center_w//2]
            high_freq_energy = np.mean(high_freq_region)
            
            if high_freq_energy < self.MIN_HIGH_FREQ_ENERGY:
                score = int((self.MIN_HIGH_FREQ_ENERGY - high_freq_energy) * 600)
                score = min(score, self.TEXTURE_WEIGHT)
                self.suspicion_score += score
                self.layer_scores['texture'] = score
        except:
            pass

        # === LAYER 5: COLOR ===
        try:
            lab_face = cv2.cvtColor(face_roi, cv2.COLOR_BGR2Lab)
            b_channel = lab_face[:, :, 2]
            avg_b = np.mean(b_channel)
            
            if avg_b > self.MAX_BLUE_CHANNEL:
                score = int((avg_b - self.MAX_BLUE_CHANNEL) * 1.5)
                score = min(score, self.COLOR_WEIGHT)
                self.suspicion_score += score
                self.layer_scores['color'] = score
        except:
            pass

        # === LAYER 6: TEMPORAL (BRIGHTNESS) ===
        current_brightness = np.mean(gray_face)
        self.brightness_history.append(current_brightness)
        
        if len(self.brightness_history) >= 12:
            brightness_std = np.std(self.brightness_history)
            if brightness_std < self.MAX_BRIGHTNESS_STABILITY:
                score = int((self.MAX_BRIGHTNESS_STABILITY - brightness_std) * 3.5)
                score = min(score, self.TEMPORAL_WEIGHT)
                self.suspicion_score += score
                self.layer_scores['temporal'] = score

        # === LAYER 7: MOIRE ===
        self._detect_moire(gray_face)

        # === LAYER 8: FLICKER ===
        self._detect_flicker(gray_face)

        # === LAYER 9-12: FULL FRAME ===
        if full_frame is not None and full_frame.size > 0:
            self._analyze_full_frame(full_frame, gray_face, face_bbox)

        # === LAYER 13: POSITION ===
        if face_bbox is not None:
            self._analyze_position(face_bbox)

        # === LAYER 14: HISTOGRAM ===
        self._analyze_histogram(gray_face)

        # === FAKE CREDIT ACCUMULATOR ===
        self.fake_credit *= self.FAKE_CREDIT_DECAY
        if self.suspicion_score > 12:
            self.fake_credit += self.suspicion_score * self.FAKE_CREDIT_ACCUMULATE_WEIGHT
        
        credit_indicator = f" [credit={self.fake_credit:.0f}/{self.FAKE_CREDIT_HARD_LIMIT:.0f}]" if self.fake_credit > 10 else ""
        print(f"Total Score: {self.suspicion_score}/{current_threshold}{' (glasses)' if self.has_glasses else ''}{credit_indicator}")
        
        if self.fake_credit > self.FAKE_CREDIT_HARD_LIMIT:
            _log("ERROR", "CREDIT_LIMIT", f"Fake credit accumulated: {self.fake_credit:.1f} > {self.FAKE_CREDIT_HARD_LIMIT}")
            self.hard_fake_timestamp = time.time()
            self.hard_fake_details = f"Accumulated fake credit {self.fake_credit:.1f}"
            self.fake_credit = 0
            return False
        
        # === REJECT DECISION ===
        if self.suspicion_score >= current_threshold:
            self.reject_reason = "SCREEN/PHOTO DETECTED"
            self.reject_details = f"Score={self.suspicion_score}"
            _log("WARN", "REJECT", f"Fake detected: {self.reject_details} layers={self.layer_scores}")
            self.moire_hard_reject = True
            self.consecutive_real_count = 0
            
            # NEW: Always store scene histogram for scene change detection (allows other people to check-in)
            self.last_scene_histogram = store_scene_histogram(full_frame)
            
            if is_screen_based_fake(self.layer_scores):
                # Hard fake = block for 15 seconds
                self.hard_fake_timestamp = time.time()
                refl = self.layer_scores.get('reflection', 0)
                moire = self.layer_scores.get('moire', 0)
                border = self.layer_scores.get('screen_border', 0)
                self.hard_fake_details = f"Screen-based replay (reflection={refl}, moire={moire}, border={border})"
                
                self.fake_credit = self.FAKE_CREDIT_HARD_LIMIT
                
                _log("ERROR", "HARD_FAKE", f"DETECTED - Blocked 15s: {self.hard_fake_details}")
                _log("INFO", "TIP", "Different person can check-in immediately (scene change detection)")
            else:
                # Soft noise = grace period
                self.grace_period_active = True
                self.grace_period_end = time.time() + 2.0
                _log("INFO", "GRACE", "Grace period activated (2s) - retrying after environmental noise")
            
            return False

        # === AI PROCESSOR ===
        if ai_processor and (not self.ai_pass):
            frame_count = int((current_time - self.start_time) * 30)
            should_check = (frame_count % self.AI_CHECK_FREQUENCY == 0)
            
            if should_check:
                ai_label, confidence, moire_val, bright_diff, std_diff = self._collect_temporal_data(face_roi, ai_processor, full_frame)
                
                self.temporal_ai_label.append(ai_label)
                self.temporal_ai_conf.append(confidence)
                if moire_val is not None:
                    self.temporal_moire.append(moire_val)
                if bright_diff is not None:
                    self.temporal_bright_diff.append(bright_diff)
                
                n_frames = len(self.temporal_ai_label)
                _log("DEBUG", "TEMPORAL", f"Frame {n_frames}/{self.TEMPORAL_MIN_FRAMES} - {ai_label} (conf={confidence:.3f})")
                
                # Temporal consensus
                decision, reason = temporal_consensus_decision({
                    'temporal_ai_label': self.temporal_ai_label,
                    'temporal_ai_conf': self.temporal_ai_conf,
                    'temporal_moire': self.temporal_moire,
                    'temporal_bright_diff': self.temporal_bright_diff,
                    'temporal_lcd_count': self.temporal_lcd_count,
                    'temporal_paused_count': self.temporal_paused_count,
                    'temporal_zero_flicker_count': self.temporal_zero_flicker_count,
                    'suspicion_score': self.suspicion_score,
                    'has_glasses': self.has_glasses
                })
                
                if decision == 'real':
                    self.ai_pass = True
                    _log("SUCCESS", "ACCEPT", f"Liveness accepted: {reason}")
                elif decision == 'fake':
                    self.fake_hard_block = True
                    self.fake_block_time = current_time
                    _log("WARN", "REJECT", f"Liveness rejected: {reason}")
                    return False
        
        if ai_processor and not self.ai_pass:
            return False
            
        return self.check_completion()

    def _detect_moire(self, gray_face):
        """Detect moire pattern (LCD screen artifacts)"""
        try:
            middle_row = gray_face[gray_face.shape[0]//2, :]
            autocorr_h = np.correlate(middle_row, middle_row, mode='full')
            autocorr_h = autocorr_h[len(autocorr_h)//2:]
            if len(autocorr_h) > 10:
                second_peak_h = np.max(autocorr_h[5:min(20, len(autocorr_h))])
                pattern_h = second_peak_h / autocorr_h[0] if autocorr_h[0] > 0 else 0
            else:
                pattern_h = 0
            
            middle_col = gray_face[:, gray_face.shape[1]//2]
            autocorr_v = np.correlate(middle_col, middle_col, mode='full')
            autocorr_v = autocorr_v[len(autocorr_v)//2:]
            if len(autocorr_v) > 10:
                second_peak_v = np.max(autocorr_v[5:min(20, len(autocorr_v))])
                pattern_v = second_peak_v / autocorr_v[0] if autocorr_v[0] > 0 else 0
            else:
                pattern_v = 0
            
            max_moire = max(pattern_h, pattern_v)
            self._last_moire_value = max_moire
            
            _log("DEBUG", "MOIRE", f"value={max_moire:.1f}")
            
            if max_moire > self.MOIRE_HARD_REJECT_THRESHOLD:
                _log("WARN", "SCREEN", f"LCD screen detected: Moire={max_moire:.1f} > {self.MOIRE_HARD_REJECT_THRESHOLD}")
                self.moire_hard_reject = True
                self.reject_reason = "LCD SCREEN DETECTED"
                return False
            
            if max_moire > self.HIGH_MOIRE_THRESHOLD:
                self.high_moire_count += 1
                if self.high_moire_count >= self.HIGH_MOIRE_COUNT_REJECT:
                    _log("WARN", "PATTERN", f"LCD pattern detected: {self.high_moire_count} consecutive high moire")
                    self.moire_hard_reject = True
                    self.reject_reason = "LCD PATTERN DETECTED"
                    return False
            else:
                self.high_moire_count = 0
            
            if max_moire > self.MOIRE_THRESHOLD:
                score = self.MOIRE_WEIGHT
                self.suspicion_score += score
                self.layer_scores['moire'] = score
                _log("DEBUG", "LAYER", f"moire={max_moire:.2f} +{score}pts (full weight - moire independent of glasses)")
        except:
            pass

    def _detect_flicker(self, gray_face):
        """Detect flicker pattern (LCD refresh or frozen frames)"""
        try:
            total_intensity = np.sum(gray_face)
            self.flicker_history.append(total_intensity)
            
            if len(self.flicker_history) >= 8:
                flicker_variance = np.var(self.flicker_history)
                if flicker_variance < self.MAX_FLICKER_VARIANCE * 1000000:
                    score = self.FLICKER_WEIGHT
                    self.suspicion_score += score
                    self.layer_scores['flicker'] = score
        except:
            pass

    def _analyze_full_frame(self, full_frame, gray_face, face_bbox):
        """Analyze full frame features"""
        if full_frame is None or full_frame.size == 0:
            return
        
        gray_full = cv2.cvtColor(full_frame, cv2.COLOR_BGR2GRAY)
        
        # Face ratio
        try:
            if face_bbox is not None:
                x, y, fw, fh = face_bbox
                frame_area = gray_full.shape[0] * gray_full.shape[1]
                face_area = fw * fh
                face_ratio = face_area / frame_area
                
                if face_ratio > self.MAX_FACE_RATIO:
                    score = self.FACE_SIZE_WEIGHT
                    self.suspicion_score += score
                    self.layer_scores['face_size'] = score
        except:
            pass
        
        # Corner analysis
        try:
            h, w = gray_full.shape
            corner_size = 50
            
            corners = [
                gray_full[0:corner_size, 0:corner_size],
                gray_full[0:corner_size, w-corner_size:w],
                gray_full[h-corner_size:h, 0:corner_size],
                gray_full[h-corner_size:h, w-corner_size:w]
            ]
            
            corner_stds = [np.std(c) for c in corners]
            avg_corner_std = np.mean(corner_stds)
            
            if avg_corner_std < self.CORNER_STD_THRESHOLD:
                score = self.FULL_FRAME_SCREEN_WEIGHT
                self.suspicion_score += score
                self.layer_scores['screen_border'] = score
        except:
            pass
        
        # Grid uniformity
        try:
            h, w = gray_full.shape
            grid_h, grid_w = h // 4, w // 4
            
            grid_means = []
            for i in range(4):
                for j in range(4):
                    y1, y2 = i * grid_h, (i+1) * grid_h
                    x1, x2 = j * grid_w, (j+1) * grid_w
                    cell = gray_full[y1:y2, x1:x2]
                    grid_means.append(np.mean(cell))
            
            grid_variance = np.var(grid_means)
            
            if grid_variance < self.GRID_VARIANCE_THRESHOLD:
                score = self.FULL_FRAME_UNIFORMITY_WEIGHT
                self.suspicion_score += score
                self.layer_scores['frame_uniform'] = score
        except:
            pass
        
        # Histogram similarity (refresh rate)
        try:
            hist = cv2.calcHist([gray_full], [0], None, [256], [0, 256])
            hist = hist.flatten() / hist.sum()
            
            self.full_frame_history.append(hist)
            
            if len(self.full_frame_history) >= 6:
                similarities = []
                for i in range(len(self.full_frame_history) - 1):
                    sim = cv2.compareHist(
                        self.full_frame_history[i].astype(np.float32),
                        self.full_frame_history[i+1].astype(np.float32),
                        cv2.HISTCMP_CORREL
                    )
                    similarities.append(sim)
                
                avg_similarity = np.mean(similarities)
                
                if avg_similarity > self.SIMILARITY_THRESHOLD:
                    score = self.SCREEN_REFRESH_WEIGHT
                    self.suspicion_score += score
                    self.layer_scores['refresh_rate'] = score
        except:
            pass

    def _analyze_position(self, face_bbox):
        """Analyze face position drift"""
        x, y, fw, fh = face_bbox
        current_face_center = (x + fw//2, y + fh//2)
        self.position_history.append(current_face_center)
        
        face_size_ratio = fw / 640.0
        
        if len(self.position_history) >= 5:
            positions = np.array(self.position_history)
            drifts = np.sqrt(np.sum(np.diff(positions, axis=0)**2, axis=1))
            avg_drift = np.mean(drifts)
            max_drift = np.max(drifts)
            
            if DEBUG_DISTANCE:
                _log("DEBUG", "DISTANCE", f"Avg position drift={avg_drift:.1f}px (max={max_drift:.1f}px) - face_size={face_size_ratio:.3f} (close=high, far=low)")
            
            if avg_drift < self.MAX_POSITION_DRIFT:
                score = 6
                self.suspicion_score += score
                self.layer_scores['position_static'] = score
                _log("DEBUG", "STATIC", f"Static position detected: drift={avg_drift:.1f} < threshold={self.MAX_POSITION_DRIFT}")

    def _analyze_histogram(self, gray_face):
        """Analyze histogram similarity (temporal)"""
        hist = cv2.calcHist([gray_face], [0], None, [256], [0, 256])
        hist = hist.flatten() / hist.sum()
        self.histogram_history.append(hist)
        
        if len(self.histogram_history) >= 6:
            similarities = []
            for i in range(len(self.histogram_history) - 1):
                sim = cv2.compareHist(
                    self.histogram_history[i].astype(np.float32),
                    self.histogram_history[i+1].astype(np.float32),
                    cv2.HISTCMP_CORREL
                )
                similarities.append(sim)
            
            avg_similarity = np.mean(similarities)
            
            if avg_similarity > self.MAX_HISTOGRAM_SIMILARITY:
                score = 7
                self.suspicion_score += score
                self.layer_scores['histogram_static'] = score

    def _collect_temporal_data(self, face_roi, ai_processor, full_frame=None):
        """Collect data for temporal window"""
        ai_label = 'uncertain'
        confidence = 0.0
        moire_val = None
        bright_diff = None
        std_diff = None
        
        # Get flicker data
        if full_frame is not None and hasattr(ai_processor, 'detect_screen_flicker'):
            flicker_score, is_lcd, bd, sd = ai_processor.detect_screen_flicker(full_frame, face_roi)
            bright_diff = bd
            std_diff = sd
            
            # Track special patterns
            if hasattr(ai_processor, 'recent_lcd_pattern') and ai_processor.recent_lcd_pattern:
                if flicker_score == 0.0:
                    self.temporal_paused_count += 1
                    _log("WARN", "TEMPORAL", f"Paused replay detected (total: {self.temporal_paused_count})")
                else:
                    # Real face detected - flicker is normal, decrement paused counter
                    if self.temporal_paused_count > 0:
                        self.temporal_paused_count = max(0, self.temporal_paused_count - 1)
                
                if is_lcd:
                    self.temporal_lcd_count += 1
                    _log("WARN", "TEMPORAL", f"LCD screen detected (total: {self.temporal_lcd_count})")
                else:
                    # Real face detected - no LCD, decrement LCD counter
                    if self.temporal_lcd_count > 0:
                        self.temporal_lcd_count = max(0, self.temporal_lcd_count - 1)
                
                if bd < 0.5 and sd < 1.0:
                    self.temporal_zero_flicker_count += 1
                else:
                    if self.temporal_zero_flicker_count > 0 and bd > 2.0:
                        self.temporal_zero_flicker_count = max(0, self.temporal_zero_flicker_count - 2)
        
        moire_val = self._last_moire_value
        
        # AI Model check
        if ai_processor.spoof_model is not None:
            try:
                img_input = cv2.resize(face_roi, (224, 224))
                results = ai_processor.spoof_model(img_input, verbose=False)
                
                probs = results[0].probs
                top1_index = int(probs.top1)
                top1_conf = float(probs.top1conf)
                class_name = results[0].names[top1_index].lower()
                
                if hasattr(probs, 'top5') and len(probs.top5) >= 2:
                    top2_conf = float(probs.top5conf[1])
                    confidence_gap = top1_conf - top2_conf
                else:
                    confidence_gap = 1.0
                
                is_real_label = any(x in class_name for x in ['real', 'live', 'true', 'genuine'])
                is_fake_label = any(x in class_name for x in ['fake', 'spoof', 'photo', 'screen', 'print'])
                
                if is_fake_label:
                    ai_label = 'fake'
                    confidence = top1_conf
                elif is_real_label:
                    if top1_conf >= 0.90 and confidence_gap >= 0.15:
                        ai_label = 'real'
                        confidence = top1_conf
                    elif top1_conf >= 0.80:
                        ai_label = 'uncertain'
                        confidence = top1_conf
                    else:
                        ai_label = 'fake'
                        confidence = top1_conf
                else:
                    ai_label = 'uncertain'
                    confidence = 0.0
                    
            except Exception as e:
                _log("ERROR", "AI_CHECK", f"Error: {e}")
        
        return ai_label, confidence, moire_val, bright_diff, std_diff

    def check_completion(self):
        """Check if liveness check is complete"""
        if self.moire_hard_reject:
            return False
        if not self.ai_pass:
            return False
        if not self.liveness_complete:
            self.liveness_complete = True
            _log("SUCCESS", "LIVENESS", "completed")
            return True
        return self.liveness_complete

    def get_elapsed_time(self):
        """Get elapsed time since start"""
        return 0 if self.start_time is None else time.time() - self.start_time
        
    def is_timeout(self):
        """Check if detection has timeout"""
        return self.get_elapsed_time() > 12.0
    
    def get_status_message(self):
        """Get status message for UI"""
        if self.hard_fake_timestamp > 0:
            elapsed = time.time() - self.hard_fake_timestamp
            if elapsed < self.hard_fake_block_duration:
                remaining = self.hard_fake_block_duration - elapsed
                return f"Blocked {int(remaining)}s", (0, 0, 255)
        if self.grace_period_active:
            remaining = self.grace_period_end - time.time()
            return f"Grace Period ({remaining:.1f}s)", (255, 165, 0)
        if self.moire_hard_reject:
            return f"SCREEN ({self.suspicion_score}pts)", (0, 0, 255)
        if not self.ai_pass:
            msg = f"Verify {self.consecutive_real_count}/{self.REQUIRED_CONSECUTIVE_BASE}"
            if self.suspicion_score > 0:
                msg += f" (sus:{self.suspicion_score})"
            if self.has_glasses:
                msg += " (glasses)"
            return msg, (255, 165, 0)
        return "Verified", (0, 255, 0)
    
    def get_debug_info(self):
        """Get debug information"""
        temporal_progress = 0
        if self.TEMPORAL_MIN_FRAMES > 0:
            temporal_progress = min(len(self.temporal_ai_label) / self.TEMPORAL_MIN_FRAMES, 1.0)
        
        return {
            "reject_reason": self.reject_reason,
            "reject_details": self.reject_details,
            "suspicion_score": self.suspicion_score,
            "layer_scores": self.layer_scores,
            "consecutive": self.consecutive_real_count,
            "ai_pass": self.ai_pass,
            "elapsed": self.get_elapsed_time(),
            "grace_period": self.grace_period_active,
            "hard_fake_blocked": self.hard_fake_timestamp > 0,
            "hard_fake_block_remaining": max(0, self.hard_fake_block_duration - (time.time() - self.hard_fake_timestamp)) if self.hard_fake_timestamp > 0 else 0,
            "hard_fake_details": self.hard_fake_details,
            "has_glasses": self.has_glasses,
            "glasses_confidence": self.glasses_confidence,
            "temporal_frames": len(self.temporal_ai_label),
            "temporal_progress": temporal_progress
        }
