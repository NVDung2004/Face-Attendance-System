"""
ai_processor.py - V6: CUSTOM TRAINED YOLO MODEL
- Face Detection: MediaPipe
- Mask Detection: YOLOv8 Detect
- Anti-Spoofing: YOLOv8 Classification (File model bạn tự train)
"""

import cv2
import face_recognition
import numpy as np
import base64
import mediapipe as mp
from ultralytics import YOLO
import os

class AIProcessor:
    def __init__(self):
        print("[INFO] Initializing AI Core (Custom Trained Model)...")
        
        # 1. FACE DETECTION (MediaPipe - Nhanh & Nhẹ)
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detector = self.mp_face_detection.FaceDetection(
            model_selection=0, min_detection_confidence=0.6
        )
        
        # 2. FACE LANDMARKS (Để check nháy mắt)
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False, max_num_faces=1, refine_landmarks=True
        )
        
        # 3. MASK DETECTION MODEL (YOLOv8 Detect)
        self.mask_model = None
        try:
            mask_path = 'models/trained_mask_model.pt'
            if os.path.exists(mask_path):
                self.mask_model = YOLO(mask_path)
                self.mask_model.conf = 0.45
                print("[OK] Mask Model Loaded")
            else:
                print(f"[WARN] Mask Model missing at {mask_path}")
        except Exception as e:
            print(f"[WARN] Error loading Mask Model: {e}")

        # 4. ANTI-SPOOFING MODEL (YOLOv8 Classify - Quan trọng nhất)
        self.spoof_model = None
        try:
            # File này là file bạn vừa train xong
            spoof_path = 'models/yolov8n-cls-spoof.pt'
            if os.path.exists(spoof_path):
                self.spoof_model = YOLO(spoof_path)
                print("[OK] Spoofing Model Loaded (Custom Trained)")
            else:
                print(f"[ERROR] CRITICAL: Spoof Model missing at {spoof_path}")
                print("Please copy yolov8n-cls-spoof.pt to models/ folder!")
        except Exception as e:
            print(f"[ERROR] Error loading Spoof Model: {e}")

        self.frame_counter = 0
        self.frame_skip = 2
        self.last_faces_cache = []
        self.last_landmarks = None
        self.last_mask_state = (False, 0.0)
        self.mask_check_countdown = 0
        
        # ANTI-REPLAY ATTACK DETECTION
        self.last_frame_for_flicker = None
        self.consecutive_zero_flicker = 0
        self.recent_lcd_pattern = False
        self.frames_since_lcd = 0
        self.last_bright_diff = 999  # Track last brightness diff
        self.last_std_diff = 999  # Track last std diff
        self.brightness_history = []

    def detect_screen_flicker(self, current_frame, face_roi):
        """
        LCD SCREEN DETECTION - Detect video replay via LCD pattern
        
        Phương pháp:
        1. So sánh brightness giữa frame hiện tại và frame trước
        2. Tính std của pixel diff để phát hiện LCD flicker
        3. LCD pattern: brightness_diff < 15 AND std_diff > 95
        4. Natural light: brightness_diff > 20 OR std_diff < 90
        
        Returns:
            tuple: (flicker_score, is_lcd_pattern, brightness_diff, std_diff)
        """
        try:
            if self.last_frame_for_flicker is None:
                self.last_frame_for_flicker = face_roi.copy()
                return 0.0, False, 0.0, 0.0
            
            # Resize cả 2 về 160×160 để tránh shape mismatch
            roi_current = cv2.resize(face_roi, (160, 160))
            roi_last = cv2.resize(self.last_frame_for_flicker, (160, 160))
            
            gray_current = cv2.cvtColor(roi_current, cv2.COLOR_BGR2GRAY)
            gray_last = cv2.cvtColor(roi_last, cv2.COLOR_BGR2GRAY)
            
            brightness_current = float(np.mean(gray_current))
            brightness_last = float(np.mean(gray_last))
            brightness_diff = abs(brightness_current - brightness_last)
            
            # Tính std của pixel difference
            std_diff = float(np.std(gray_current.astype(int) - gray_last.astype(int)))
            
            # LCD PATTERN DETECTION
            # LCD screen: brightness thấp + std cao (pixel flicker không đồng đều)
            # Natural: brightness cao + std thấp (ánh sáng thay đổi đồng đều)
            is_lcd_pattern = (brightness_diff < 20 and std_diff > 80)
            
            flicker_score = (brightness_diff * 0.6) + (std_diff * 0.4)
            
            # DEBUG: Always show flicker values
            print(f"[FLICKER] bright_diff={brightness_diff:.1f}, std_diff={std_diff:.1f}, lcd={is_lcd_pattern}")
            
            # Track LCD pattern
            if is_lcd_pattern:
                self.recent_lcd_pattern = True
                self.frames_since_lcd = 0
                print(f"[WARN] LCD DETECTED: bright={brightness_diff:.1f}, std={std_diff:.1f}, score={flicker_score:.1f}")
            else:
                self.frames_since_lcd += 1
                if self.frames_since_lcd > 10:
                    self.recent_lcd_pattern = False
            
            # Track consecutive zero flicker
            if flicker_score == 0.0:
                self.consecutive_zero_flicker += 1
            else:
                self.consecutive_zero_flicker = 0
            
            # Track brightness stability (static video detection)
            self.brightness_history.append(brightness_current)
            if len(self.brightness_history) > 20:
                self.brightness_history.pop(0)
            
            # Store last values for external access
            self.last_bright_diff = brightness_diff
            self.last_std_diff = std_diff
            
            self.last_frame_for_flicker = face_roi.copy()
            
            return flicker_score, is_lcd_pattern, brightness_diff, std_diff
            
        except Exception as e:
            print(f"[ERROR] Flicker detection error: {e}")
            return 0.0, False, 0.0, 0.0
    
    def check_spoofing_v2(self, face_roi, full_frame=None):
        """
        Use YOLO Classification model for Real/Fake detection.
        COMPREHENSIVE ANTI-SPOOFING with LCD detection
        """
        # STEP 1: FLICKER ANALYSIS (if full_frame provided)
        if full_frame is not None:
            flicker_score, is_lcd, bright_diff, std_diff = self.detect_screen_flicker(full_frame, face_roi)
            
            # REJECT: LCD pattern detected + zero flicker = Paused video replay
            if self.recent_lcd_pattern and flicker_score == 0.0:
                print(f"[BLOCKED] Paused replay: LCD pattern to zero flicker (frames_since={self.frames_since_lcd})")
                return False, "Paused Video"
            
            # REJECT: LCD pattern detected (active screen attack)
            if is_lcd:
                print(f"[BLOCKED] LCD screen: Video replay detected (bright={bright_diff:.1f}, std={std_diff:.1f})")
                return False, f"LCD Screen ({flicker_score:.0f})"
            
            # REJECT: Zero flicker (bright_diff=0 AND std_diff=0) - static frame
            # Real faces can have 2-3 similar frames when still, video replay has 5+
            # Track zero flicker but don't hard block - let caller decide
            is_zero_flicker = (bright_diff < 0.5 and std_diff < 1.0)
            if is_zero_flicker:
                self.consecutive_zero_flicker += 1
                # After 5 consecutive, hard block
                if self.consecutive_zero_flicker >= 5:
                    print(f"[BLOCKED] Zero flicker: {self.consecutive_zero_flicker} static frames")
                    return False, "Zero Flicker"
            else:
                self.consecutive_zero_flicker = 0
            
            # REJECT: Static video (5+ consecutive zero frames)
            if flicker_score == 0.0 and self.consecutive_zero_flicker >= 5:
                # Check brightness stability
                if len(self.brightness_history) >= 10:
                    brightness_std = np.std(self.brightness_history[-10:])
                    if brightness_std < 2.0:  # Very stable = static image/video
                        print(f"[BLOCKED] Static video: {self.consecutive_zero_flicker} zero frames, brightness_std={brightness_std:.2f}")
                        return False, f"Static Video ({self.consecutive_zero_flicker})"
        
        # STEP 2: AI MODEL CHECK
        if self.spoof_model is None:
            print("[ERROR] CRITICAL: SPOOF MODEL NOT LOADED!")
            print("File 'models/yolov8n-cls-spoof.pt' does not exist")
            print("BLOCKING all attempts for safety")
            return False, "NO MODEL - BLOCKED"

        try:
            # 1. Resize ảnh về 224x224 (Kích thước chuẩn lúc train YOLO Classify)
            img_input = cv2.resize(face_roi, (224, 224))
            
            # 2. Đưa vào model để dự đoán
            results = self.spoof_model(img_input, verbose=False)
            
            # 3. Lấy kết quả
            probs = results[0].probs
            top1_index = int(probs.top1)
            top1_conf = float(probs.top1conf)
            class_name = results[0].names[top1_index].lower()
            
            # Get top2 for comparison
            if hasattr(probs, 'top5'):
                top5_indices = probs.top5
                top5_confs = probs.top5conf
                if len(top5_indices) >= 2:
                    top2_index = int(top5_indices[1])
                    top2_conf = float(top5_confs[1])
                    top2_name = results[0].names[top2_index].lower()
                    confidence_gap = top1_conf - top2_conf
                else:
                    top2_name = "N/A"
                    confidence_gap = 1.0
            else:
                top2_name = "N/A"
                confidence_gap = 1.0
            
            # DEBUG LOG
            print(f"[AI] Model Results:")
            print(f"   Top1: '{class_name}' (conf={top1_conf:.3f})")
            print(f"   Top2: '{top2_name}' (gap={confidence_gap:.3f})")
            
            # Track if this was a zero flicker frame (for caller to decide if to count)
            zero_flicker_frame = is_zero_flicker if 'is_zero_flicker' in dir() else False
            
            # 4. Logic phán đoán CHẶT HƠN
            is_real_label = any(x in class_name for x in ['real', 'live', 'true', 'genuine'])
            is_fake_label = any(x in class_name for x in ['fake', 'spoof', 'photo', 'screen', 'print'])
            
            # CASE 1: Model says REAL
            if is_real_label:
                # Require confidence > 90% AND gap with top2 > 0.15
                if top1_conf > 0.90 and confidence_gap > 0.15:
                    print(f"[PASS] Real face detected (conf={top1_conf:.3f}, gap={confidence_gap:.3f})")
                    return True, f"Real ({top1_conf:.2f})"
                # Medium confidence (80-90%) - SUSPICIOUS
                elif top1_conf > 0.80:
                    print(f"[WARN] UNCERTAIN: Real but low confidence ({top1_conf:.3f})")
                    return False, f"Uncertain Real ({top1_conf:.2f})"
                # Low confidence < 80% - VERY SUSPICIOUS
                else:
                    print(f"[REJECT] Real label but very low confidence ({top1_conf:.3f})")
                    return False, f"Low Conf ({top1_conf:.2f})"
            
            # CASE 2: Model says FAKE
            elif is_fake_label:
                print(f"[REJECT] Fake detected - '{class_name}' (conf={top1_conf:.3f})")
                return False, f"Spoof: {class_name} ({top1_conf:.2f})"
            
            # CASE 3: Unknown label
            else:
                print(f"[WARN] UNKNOWN CLASS: '{class_name}' - BLOCKING for safety")
                return False, f"Unknown: {class_name}"

        except Exception as e:
            print(f"[ERROR] Spoof Check Error: {e}")
            import traceback
            traceback.print_exc()
            # If error -> BLOCK for safety
            return False, "Check Error"

    def detect_face(self, frame):
        """
        Return both bbox and face_roi to track position
        """
        self.frame_counter += 1
        # Skip frame để tối ưu FPS
        if self.frame_counter % self.frame_skip != 0 and self.last_faces_cache:
            return self.last_faces_cache

        try:
            h, w = frame.shape[:2]
            
            # Resize nhỏ để detect cho nhanh (320px width)
            scale = 320 / w
            detect_h = int(h * scale)
            rgb_small = cv2.cvtColor(cv2.resize(frame, (320, detect_h)), cv2.COLOR_BGR2RGB)
            
            results = self.face_detector.process(rgb_small)
            
            # Chạy mesh song song (lấy landmarks)
            self.last_landmarks = self.face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            
            faces = []
            if results.detections:
                for det in results.detections:
                    bbox = det.location_data.relative_bounding_box
                    x = int(bbox.xmin * w)
                    y = int(bbox.ymin * h)
                    bw = int(bbox.width * w)
                    bh = int(bbox.height * h)
                    
                    # Save CENTER before padding
                    center_x = x + bw // 2
                    center_y = y + bh // 2
                    
                    # Padding rộng ra 30% để lấy hết khuôn mặt cho AI xem
                    pad = int(max(bw, bh) * 0.30)
                    x1 = max(0, x - pad)
                    y1 = max(0, y - pad)
                    x2 = min(w, x + bw + pad)
                    y2 = min(h, y + bh + pad)
                    
                    face_roi = frame[y1:y2, x1:x2]
                    
                    if face_roi.shape[0] > 50:
                        # RETURN: original center + padded bbox + roi
                        faces.append({
                            'center': (center_x, center_y),  # Center TRƯỚC padding
                            'bbox': (x1, y1, x2 - x1, y2 - y1),  # Bbox SAU padding
                            'roi': cv2.resize(face_roi, (160, 160))  # Resized ROI
                        })
            
            self.last_faces_cache = faces
            return faces
        except Exception as e:
            print(f"Detect Error: {e}")
            return self.last_faces_cache
    def get_full_face_landmarks(self):
        if self.last_landmarks and self.last_landmarks.multi_face_landmarks:
            return self.last_landmarks.multi_face_landmarks[0].landmark
        return None

    def get_face_landmarks_for_ear(self, dims):
        if not self.last_landmarks or not self.last_landmarks.multi_face_landmarks: return None
        h, w = dims
        lm = self.last_landmarks.multi_face_landmarks[0].landmark
        try:
            # Tọa độ mắt trái/phải để tính Blink
            l = np.array([np.array([lm[i].x*w, lm[i].y*h]) for i in [362,385,387,263,373,380]])
            r = np.array([np.array([lm[i].x*w, lm[i].y*h]) for i in [33,160,158,133,153,144]])
            return {'left_eye':l, 'right_eye':r}
        except: return None

    def detect_mask_with_confidence(self, face_img):
        if not self.mask_model: return False, 0.0
        
        # Cơ chế countdown để không check mask liên tục (tối ưu FPS)
        self.mask_check_countdown -= 1
        if self.mask_check_countdown > 0: return self.last_mask_state
        
        try:
            # Resize về 128x128 cho nhẹ
            res = self.mask_model(cv2.resize(face_img, (128,128)), verbose=False)
            has, conf = False, 0.0
            for r in res:
                for box in r.boxes:
                    # Class 0 thường là 'Mask' (tùy model bạn train)
                    if int(box.cls[0]) == 0 and float(box.conf[0]) > conf: 
                        has, conf = True, float(box.conf[0])
            
            self.last_mask_state = (has, conf)
            self.mask_check_countdown = 15 # Check lại sau 15 frame
            return has, conf
        except: return False, 0.0

    def get_embedding(self, img, extract_upper=False):
        try:
            if img is None: return None
            # Nếu có khẩu trang -> Chỉ cắt phần trên (mắt + trán)
            if extract_upper: 
                img = cv2.resize(img[0:int(img.shape[0]*0.6),:], (160,160))
            
            rgb = np.ascontiguousarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            encs = face_recognition.face_encodings(rgb, [(0,rgb.shape[1],rgb.shape[0],0)], 1, 'large')
            return encs[0] if encs else None
        except: return None

    def encode_vector_to_base64(self, emb):
        return base64.b64encode(emb.astype(np.float32).tobytes()).decode('utf-8') if emb is not None else None