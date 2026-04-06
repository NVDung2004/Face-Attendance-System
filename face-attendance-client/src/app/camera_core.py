import cv2
import threading
import time
import numpy as np
import traceback
from threading import Lock
from tkinter import messagebox
from PIL import Image, ImageDraw, ImageFont

from app.constants import AppConfig
from app.fast_hybrid_liveness import FastHybridLivenessTracker 

# ============================================================================
# FPS TRACKER
# ============================================================================
class FPSTracker:
    def __init__(self):
        self.prev_time = time.time()
        self.fps = 0
        self.frame_count = 0
        
    def update(self):
        self.frame_count += 1
        curr_time = time.time()
        elapsed = curr_time - self.prev_time
        
        if elapsed >= 0.5:
            self.fps = self.frame_count / elapsed
            self.frame_count = 0
            self.prev_time = curr_time
        return self.fps

# ============================================================================
# CAMERA MANAGER
# ============================================================================
class CameraManager:
    def __init__(self, colors):
        self.colors = colors
        self.selected_camera = None
        self.camera = None
        self.camera_running = False
        self.fps_tracker = FPSTracker()

    def detect_cameras_async(self, mode_badge):
        def detect():
            mode_badge.config(text="Detecting...", bg=self.colors['accent_orange'])
            self.selected_camera = 0
            time.sleep(0.5) 
            mode_badge.config(text=f"Camera 0 (Main)",
                              bg=self.colors['accent_green'], fg="white")
            messagebox.showinfo("Camera", f"Camera 0 ready")
        threading.Thread(target=detect, daemon=True).start()

    def start_camera(self):
        if self.selected_camera is None:
            self.selected_camera = 0
        try:
            print(f" Opening camera index {self.selected_camera}...")
            self.camera = cv2.VideoCapture(self.selected_camera, cv2.CAP_DSHOW)
            
            if not self.camera.isOpened():
                self.camera = cv2.VideoCapture(self.selected_camera)
            
            if not self.camera.isOpened():
                return False

            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            self.camera_running = True
            self.fps_tracker = FPSTracker()
            print(f" Camera {self.selected_camera} started (720p @ 30fps)")
            return True
        except Exception as e:
            print(f" Camera error: {e}")
            return False

    def stop_camera(self):
        self.camera_running = False
        if self.camera:
            self.camera.release()
            self.camera = None

    def reset_all_cache(self):
        """ CLEAR ALL CACHE WHEN CAMERA STOPS"""
        # 🔄 Reset Face Processor state
        self.face_processor.cached_face_bbox = None
        self.face_processor.cached_face_roi = None
        self.face_processor.cache_valid_until = 0
        self.face_processor.last_face_center = None
        self.face_processor.consecutive_detections = 0
        self.face_processor.last_result = None
        self.face_processor.last_result_time = 0
        self.face_processor.security_lockout_until = 0
        self.face_processor.lockout_reason = ""
        
        # 🔄 Reset Liveness Tracker - FULL SESSION RESET
        if hasattr(self.face_processor.liveness_tracker, 'reset_session'):
            self.face_processor.liveness_tracker.reset_session()
        else:
            self.face_processor.liveness_tracker.reset()
        
        # 🔄 Reset frame counter
        self.face_processor.frame_counter = 0
        
        print("[CACHE] All caches cleared!")

    def read(self):
        if not self.camera_running or self.camera is None:
            return False, None
        
        ret, frame = self.camera.read()
        if ret:
            self.fps_tracker.update()
        return ret, frame

    def get_fps(self):
        if self.fps_tracker:
            return self.fps_tracker.fps
        return 0.0

# ============================================================================
# FACE PROCESSOR
# ============================================================================
class FaceProcessor:
    def __init__(self, ai_processor, api_client, audio_manager, colors):
        self.ai_processor = ai_processor
        self.api_client = api_client
        self.audio_manager = audio_manager
        self.colors = colors

        self.processing_lock = Lock()
        self.is_processing = False
        self.cooldown_duration = 1.5
        self.min_stable_detections = 1 
        self.consecutive_detections = 0
        self.last_process_time = 0
        self.last_result = None
        self.last_result_time = 0
        self.security_lockout_until = 0 
        self.lockout_reason = ""       
        self.liveness_tracker = FastHybridLivenessTracker()
        self.last_face_center = None
        self.current_mask_status = False

        self.process_every_n_frames = 1
        self.cached_face_bbox = None
        self.cached_face_roi = None
        self.cache_valid_until = 0
        self.cache_duration = 0.1 
        self.frame_counter = 0

        self.ui_colors = {
            'bg_dark': (18, 18, 22), 
            'bg_card': (28, 28, 35),
            'accent_green': (72, 207, 173), 
            'accent_orange': (255, 179, 71),
            'text_primary': (255, 255, 255),
            'text_secondary': (158, 158, 168),
        }

    def _assess_face_quality(self, face_roi):
        if face_roi.size == 0: return 0.0
        gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        sharpness = cv2.Laplacian(gray, cv2.CV_64F).var()
        sharpness_score = min(sharpness / 100.0, 1.0)
        brightness = np.mean(gray)
        brightness_score = 1.0 - abs(brightness - 130) / 130.0
        return (sharpness_score * 0.7) + (max(0, brightness_score) * 0.3)

   
    def process_attendance_frame(self, frame, fps, current_time):
        #  START TIMER: Face Detection
        detection_start = time.time()
        
        h, w = frame.shape[:2]

        # Kiểm tra khóa bảo mật (khi phát hiện giả mạo)
        if current_time < self.security_lockout_until:
            return frame, None
        else:
            if self.security_lockout_until > 0:
                self.liveness_tracker.reset()
                self.security_lockout_until = 0
                self.lockout_reason = ""
                self.consecutive_detections = 0
                self.last_face_center = None
                self.cached_face_bbox = None

        should_process = (self.frame_counter % self.process_every_n_frames == 0)
        self.frame_counter += 1
        result = None
        
        if should_process:
            use_cached = (current_time < self.cache_valid_until and 
                          self.cached_face_bbox is not None)
            
            if use_cached:
                face_dict = {
                    'bbox': self.cached_face_bbox,
                    'roi': self.cached_face_roi,
                    'center': self.last_face_center
                }
                processed_faces = [face_dict]
            else:
                processed_faces = self.ai_processor.detect_face(frame)
                
                if len(processed_faces) > 0:
                    face_dict = processed_faces[0]
                    if isinstance(face_dict, dict) and 'bbox' in face_dict:
                        self.cached_face_bbox = face_dict['bbox']
                        x, y, fw, fh = face_dict['bbox']
                        self.cached_face_roi = frame[y:y+fh, x:x+fw].copy()
                        self.cache_valid_until = current_time + self.cache_duration
            
            if len(processed_faces) > 0:
                face_dict = processed_faces[0]
                
                if isinstance(face_dict, dict) and 'center' in face_dict:
                    current_face_center = face_dict['center']
                    x, y, fw, fh = face_dict['bbox']
                    face_roi = face_dict['roi']
                elif isinstance(face_dict, dict):
                    x, y, fw, fh = face_dict['bbox']
                    current_face_center = (x + fw//2, y + fh//2)
                    face_roi = face_dict['roi']
                elif isinstance(face_dict, (list, tuple)) and len(face_dict) == 4:
                    x, y, fw, fh = face_dict
                    current_face_center = (x + fw//2, y + fh//2)
                    face_roi = frame[y:y+fh, x:x+fw]
                else:
                    face_roi = face_dict
                    fh, fw = face_roi.shape[:2]
                    x, y = (w - fw) // 2, (h - fh) // 2
                    current_face_center = (w//2, h//2)

                # Kiểm tra Mask định kỳ
                if self.frame_counter % 5 == 0:
                    has_mask = False
                    if face_roi.size > 0 and hasattr(self.ai_processor, 'detect_mask_with_confidence'):
                        has_mask, conf = self.ai_processor.detect_mask_with_confidence(face_roi)
                        self.current_mask_status = has_mask
                
                is_same_person = False
                if self.last_face_center is not None:
                    distance = np.sqrt(
                        (current_face_center[0] - self.last_face_center[0])**2 + 
                        (current_face_center[1] - self.last_face_center[1])**2
                    )
                    if distance < 150:
                        is_same_person = True
                
                time_since_last = current_time - self.last_process_time
                in_cooldown = (time_since_last < self.cooldown_duration) and is_same_person
                
                if in_cooldown:
                    self.liveness_tracker.reset()
                    self.consecutive_detections = 0
                else:
                    #  DETECT COMPLETED - START LIVENESS CHECK
                    detection_time = (time.time() - detection_start) * 1000
                    print(f"[TIMER]  Face Detection: {detection_time:.1f}ms")
                    
                    liveness_start = time.time()
                    self.liveness_tracker.update(face_roi, None, (x,y,fw,fh), 
                                                 self.ai_processor, full_frame=frame)
                    liveness_time = (time.time() - liveness_start) * 1000
                    print(f"[TIMER]  Liveness Check: {liveness_time:.1f}ms")

                    if self.liveness_tracker.moire_hard_reject:
                        print("[SECURITY] ALERT: Fake Screen Detected")
                        self.security_lockout_until = current_time + 4.0
                        self.lockout_reason = "FAKE SCREEN DETECTED"
                        self.consecutive_detections = 0
                        self.last_face_center = None
                        self.cached_face_bbox = None
                        self.audio_manager.play_error_beep()
                        return frame, None

                    elif not self.liveness_tracker.ai_pass:
                        self.consecutive_detections = 0
                    
                    elif self.liveness_tracker.check_completion():
                        self.consecutive_detections += 1
                        quality = self._assess_face_quality(face_roi)
                        
                        if (self.consecutive_detections >= self.min_stable_detections and
                            not self.is_processing and
                            quality > 0.25):
                            
                            result = self.process_face_auto(face_roi, detection_start)
                            
                            if result:
                                self.consecutive_detections = 0
                                self.liveness_tracker.reset()
                                self.last_face_center = current_face_center
                                self.last_process_time = current_time
                                self.cached_face_bbox = None
                            else:
                                self.consecutive_detections = 0
                                self.liveness_tracker.reset()

            else:
                if self.consecutive_detections > 0 or self.liveness_tracker.suspicion_score > 0:
                    self.liveness_tracker.reset()
                self.consecutive_detections = 0
                self.last_face_center = None
                self.cached_face_bbox = None

        # Vẽ Card kết quả (nếu có)
        if self.last_result and (current_time - self.last_result_time) < 4:
            frame = self._draw_result_card(frame, current_time)
        else:
            self.last_result = None

        return frame, result

    # ---------------------------------------------------------
    def process_face_auto(self, face_roi, detection_start=None):
        if self.is_processing: return None
        
        with self.processing_lock:
            self.is_processing = True
            try:
                embedding = None
                
                # Chiến thuật 1: Theo trạng thái Mask
                try:
                    embedding = self.ai_processor.get_embedding(face_roi, extract_upper=self.current_mask_status)
                except: pass
                
                # Chiến thuật 2: Fallback ngược lại
                if embedding is None:
                    try:
                        embedding = self.ai_processor.get_embedding(face_roi, extract_upper=not self.current_mask_status)
                    except: pass
                
                # Chiến thuật 3: Resize ảnh lớn
                if embedding is None:
                    try:
                        enlarged = cv2.resize(face_roi, (200, 200), interpolation=cv2.INTER_CUBIC)
                        embedding = self.ai_processor.get_embedding(enlarged, extract_upper=True)
                    except: pass

                if embedding is None: return None

                face_vector_b64 = self.ai_processor.encode_vector_to_base64(embedding)
                if face_vector_b64 is None: return None

                #  START TIMER: API Check-in Processing
                api_start = time.time()
                result = self.api_client.process_attendance(face_vector_b64=face_vector_b64)
                api_time = (time.time() - api_start) * 1000
                print(f"[TIMER]  API Check-in: {api_time:.1f}ms")
                
                if not result: return None

                # Xử lý kết quả trả về
                if result.get("isOverridden") == True:
                    # Logic Admin Override
                    display_result = {
                        "fullName": result.get("fullName", "Employee"),
                        "employeeCode": result.get("employeeCode", "N/A"),
                        "attendanceStatus": result.get("officialStatus") or result.get("attendanceStatus", "N/A"),
                        "checkInTime": result.get("officialCheckInTime") or result.get("checkInTime") or "",
                        "checkOutTime": result.get("officialCheckOutTime") or result.get("checkOutTime") or "--",
                        "position": result.get("position", "N/A"),
                        "department": result.get("department", "N/A")
                    }
                    self.last_result = display_result
                    self.last_result_time = time.time() 
                    self.audio_manager.play_sound("welcome")
                    return display_result

                # Logic Chấm công thường
                if detection_start is not None:
                    total_time = (time.time() - detection_start) * 1000
                    print(f"[TIMER]  TOTAL Check-in Process: {total_time:.1f}ms")
                print(f"[TIMER]  Result: {result.get('fullName', 'N/A')} - {result.get('attendanceStatus', 'N/A')}")
                
                self.last_result = result
                self.last_result_time = time.time()
                self.audio_manager.play_success_beep()
                return result
                
            except Exception as e:
                print(f"Error processing face: {e}")
                traceback.print_exc()
                return None
            finally:
                self.is_processing = False

    # ---------------------------------------------------------
    # HÀM VẼ CARD KẾT QUẢ (GIỮ NGUYÊN ĐỂ HIỂN THỊ ĐẸP)
    # ---------------------------------------------------------
    def _draw_result_card(self, frame, current_time):
        try:
            name = self.last_result.get('fullName', 'Unknown')
            position = self.last_result.get('position', 'N/A')
            department = self.last_result.get('department', 'N/A')
            status = self.last_result.get('attendanceStatus', 'N/A')
            check_time = self.last_result.get('checkInTime', '')

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(frame_rgb)
            h, w = frame.shape[:2]

            card_width = 400
            card_height = 120
            card_x = 20
            card_y = h - card_height - 20
            border_radius = 12

            overlay_img = Image.new('RGBA', pil_img.size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay_img)
            
            # Vẽ bóng đổ
            overlay_draw.rounded_rectangle(
                [(card_x + 2, card_y + 2), (card_x + card_width + 2, card_y + card_height + 2)],
                radius=border_radius, fill=(0, 0, 0, 60)
            )
            # Vẽ nền card
            overlay_draw.rounded_rectangle(
                [(card_x, card_y), (card_x + card_width, card_y + card_height)],
                radius=border_radius, fill=(28, 28, 35, 230)
            )
            
            # Vẽ vạch màu trạng thái
            status_color = (72, 207, 173) if status in ['ON_TIME', 'FULL_TIME'] else (255, 179, 71)
            overlay_draw.rounded_rectangle(
                [(card_x, card_y), (card_x + 6, card_y + card_height)],
                radius=2, fill=(*status_color, 255)
            )

            pil_img = Image.alpha_composite(pil_img.convert('RGBA'), overlay_img).convert('RGB')
            draw = ImageDraw.Draw(pil_img)

            # Load Font
            try:
                font_name = ImageFont.truetype("arial.ttf", 20)
                font_info = ImageFont.truetype("arial.ttf", 14)
                font_status = ImageFont.truetype("arial.ttf", 15)
            except:
                font_name = font_info = font_status = ImageFont.load_default()

            content_x = card_x + 20

            # Vẽ thông tin chữ
            draw.text((content_x, card_y + 15), self._convert_vietnamese_to_ascii(name), font=font_name, fill=(255, 255, 255))
            
            dept_text = f"{self._convert_vietnamese_to_ascii(position)} • {self._convert_vietnamese_to_ascii(department)}"
            draw.text((content_x, card_y + 45), dept_text, font=font_info, fill=(158, 158, 168))

            status_display = self._format_status_display(status)
            formatted_time = self._format_check_time(check_time)
            
            draw.text((content_x, card_y + 75), status_display, font=font_status, fill=status_color)
            
            if formatted_time:
                draw.text((content_x, card_y + 95), formatted_time, font=font_info, fill=(120, 120, 130))

            return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

        except Exception:
            return frame

    def _format_check_time(self, check_time_str):
        try:
            if not check_time_str: return ""
            if 'T' in check_time_str:
                date_part, time_part = check_time_str.split('T')
                time_only = time_part.split('.')[0]
                hours_minutes = ':'.join(time_only.split(':')[:2])
                year, month, day = date_part.split('-')
                return f"{day}/{month}/{year}  {hours_minutes}"
            return check_time_str[:16]
        except: return ""

    def _format_status_display(self, status):
        status_map = {
            'ON_TIME': 'On Time', 'LATE': 'Late', 'EARLY_LEAVE': 'Early Leave',
            'LATE_EARLY_LEAVE': 'Late & Early Leave', 'FULL_TIME': 'Full Time',
            'HALF_DAY': 'Half Day', 'ABSENT': 'Absent'
        }
        return status_map.get(status, status.replace('_', ' ').title())

    def _convert_vietnamese_to_ascii(self, text):
        if not text: return "Unknown"
        vietnamese_chars = {
            'à': 'a', 'á': 'a', 'ả': 'a', 'ã': 'a', 'ạ': 'a', 'ă': 'a', 'ằ': 'a', 'ắ': 'a', 'ẳ': 'a', 'ẵ': 'a', 'ặ': 'a',
            'â': 'a', 'ầ': 'a', 'ấ': 'a', 'ẩ': 'a', 'ẫ': 'a', 'ậ': 'a', 'è': 'e', 'é': 'e', 'ẻ': 'e', 'ẽ': 'e', 'ẹ': 'e',
            'ê': 'e', 'ề': 'e', 'ế': 'e', 'ể': 'e', 'ễ': 'e', 'ệ': 'e', 'ì': 'i', 'í': 'i', 'ỉ': 'i', 'ĩ': 'i', 'ị': 'i',
            'ò': 'o', 'ó': 'o', 'ỏ': 'o', 'õ': 'o', 'ọ': 'o', 'ô': 'o', 'ồ': 'o', 'ố': 'o', 'ổ': 'o', 'ỗ': 'o', 'ộ': 'o',
            'ơ': 'o', 'ờ': 'o', 'ớ': 'o', 'ở': 'o', 'ỡ': 'o', 'ợ': 'o', 'ù': 'u', 'ú': 'u', 'ủ': 'u', 'ũ': 'u', 'ụ': 'u',
            'ư': 'u', 'ừ': 'u', 'ứ': 'u', 'ử': 'u', 'ữ': 'u', 'ự': 'u', 'ỳ': 'y', 'ý': 'y', 'ỷ': 'y', 'ỹ': 'y', 'ỵ': 'y',
            'đ': 'd',
            'À': 'A', 'Á': 'A', 'Ả': 'A', 'Ã': 'A', 'Ạ': 'A', 'Ă': 'A', 'Ằ': 'A', 'Ắ': 'A', 'Ẳ': 'A', 'Ẵ': 'A', 'Ặ': 'A',
            'Â': 'A', 'Ầ': 'A', 'Ấ': 'A', 'Ẩ': 'A', 'Ẫ': 'A', 'Ậ': 'A', 'È': 'E', 'É': 'E', 'Ẻ': 'E', 'Ẽ': 'E', 'Ẹ': 'E',
            'Ê': 'E', 'Ề': 'E', 'Ế': 'E', 'Ể': 'E', 'Ễ': 'E', 'Ệ': 'E', 'Ì': 'I', 'Í': 'I', 'Ỉ': 'I', 'Ĩ': 'I', 'Ị': 'I',
            'Ò': 'O', 'Ó': 'O', 'Ỏ': 'O', 'Õ': 'O', 'Ọ': 'O', 'Ô': 'O', 'Ồ': 'O', 'Ố': 'O', 'Ổ': 'O', 'Ỗ': 'O', 'Ộ': 'O',
            'Ơ': 'O', 'Ờ': 'O', 'Ớ': 'O', 'Ở': 'O', 'Ỡ': 'O', 'Ợ': 'O', 'Ù': 'U', 'Ú': 'U', 'Ủ': 'U', 'Ũ': 'U', 'Ụ': 'U',
            'Ư': 'U', 'Ừ': 'U', 'Ứ': 'U', 'Ử': 'U', 'Ữ': 'U', 'Ự': 'U', 'Ỳ': 'Y', 'Ý': 'Y', 'Ỷ': 'Y', 'Ỹ': 'Y', 'Ỵ': 'Y',
            'Đ': 'D'
        }
        result = ""
        for char in text:
            result += vietnamese_chars.get(char, char)
        return result

    def process_test_frame(self, frame, fps):
        return frame