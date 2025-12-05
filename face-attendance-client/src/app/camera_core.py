"""Camera management and face processing core."""
import cv2
import threading
import time
import numpy as np
from threading import Lock
from tkinter import messagebox
from .constants import AppConfig


class CameraManager:
    """Manages camera detection and operations"""

    def __init__(self, colors):
        self.colors = colors
        self.selected_camera = None
        self.camera = None
        self.camera_running = False

    def detect_cameras_async(self, mode_badge):
        """Enhanced camera detection with status updates - FORCE CAMERA 1 FOR iVCAM"""
        def detect():
            mode_badge.config(text="Detecting...", bg=self.colors['accent_orange'])

            # FORCE SET CAMERA 1 FOR iVCAM
            self.selected_camera = 1
            mode_badge.config(text=f"Camera 1 (iVCam)",
                             bg=self.colors['accent_green'], fg="white")
            messagebox.showinfo("Camera", f"Camera 1 (iVCam) ready")

        threading.Thread(target=detect, daemon=True).start()

    def start_camera(self):
        """Start camera with optimal settings - FORCE CAMERA 1"""
        # FORCE CAMERA 1 FOR iVCAM
        if self.selected_camera is None:
            print("⚠️ No camera pre-selected, forcing iVCam at index 1...")
            self.selected_camera = 1
        
        try:
            print(f"🔌 Opening camera index {self.selected_camera}...")
            self.camera = cv2.VideoCapture(self.selected_camera)
            
            if not self.camera.isOpened():
                print(f"❌ Camera {self.selected_camera} failed to open")
                return False

            # Set camera properties
            self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            self.camera.set(cv2.CAP_PROP_FPS, 30)
            
            self.camera_running = True
            print(f"✅ Camera {self.selected_camera} started successfully")
            return True
            
        except Exception as e:
            print(f"❌ Camera error: {e}")
            return False

    def stop_camera(self):
        """Stop camera"""
        self.camera_running = False
        if self.camera:
            self.camera.release()
            self.camera = None


class FaceProcessor:
    """Handles face processing and attendance logic"""

    def __init__(self, ai_processor, api_client, audio_manager, colors):
        self.ai_processor = ai_processor
        self.api_client = api_client
        self.audio_manager = audio_manager
        self.colors = colors

        # Processing state
        self.processing_lock = Lock()
        self.is_processing = False
        self.last_successful_operation = {}
        self.cooldown_duration = AppConfig.COOLDOWN_DURATION
        self.min_stable_detections = AppConfig.MIN_STABLE_DETECTIONS
        self.consecutive_detections = 0
        self.last_process_time = 0
        self.last_result = None
        self.last_result_time = 0

        # Frame processing
        self.process_every_n_frames = AppConfig.PROCESS_EVERY_N_FRAMES
        self.frame_counter = 0
        
        self.ui_colors = {
            'bg_dark': (18, 18, 22),
            'bg_card': (28, 28, 35),
            'accent_green': (72, 207, 173),
            'accent_orange': (255, 179, 71),
            'accent_red': (255, 107, 107),
            'accent_blue': (100, 181, 246),
            'text_primary': (255, 255, 255),
            'text_secondary': (158, 158, 168),
            'border': (55, 55, 65),
        }

    def process_attendance_frame(self, frame, fps, current_time, camera_panel=None):
        """Process frame for attendance"""
        should_process = (self.frame_counter % self.process_every_n_frames == 0)
        self.frame_counter += 1
        result = None

        if should_process:
            processed_faces = self.ai_processor.detect_face(frame)

            if len(processed_faces) > 0:
                self.consecutive_detections += 1
                time_since_last = current_time - self.last_process_time

                if camera_panel:
                    camera_panel.update_stats(
                        fps=fps,
                        detection_count=self.consecutive_detections,
                        cooldown_remaining=max(0, self.cooldown_duration - time_since_last)
                    )

                if (self.consecutive_detections >= self.min_stable_detections and
                    not self.is_processing and
                    time_since_last >= self.cooldown_duration):

                    result = self.process_face_auto(processed_faces[0])
                    self.last_process_time = current_time

                    if result:
                        self.last_result = result
                        self.last_result_time = current_time
                        self.consecutive_detections = 0
                        self.audio_manager.play_success_beep()
                    else:
                        self.consecutive_detections = 0
                        self.audio_manager.play_error_beep()
            else:
                self.consecutive_detections = 0
                if camera_panel:
                    camera_panel.update_stats(
                        fps=fps,
                        detection_count=0,
                        cooldown_remaining=max(0, self.cooldown_duration - (current_time - self.last_process_time))
                    )

        frame = self.draw_attendance_ui(frame, fps, current_time)
        return frame, result

    def process_test_frame(self, frame, fps):
        """Process frame for testing - modern minimal design"""
        h, w = frame.shape[:2]

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 50), self.ui_colors['bg_dark'], -1)
        cv2.addWeighted(overlay, 0.85, frame, 0.15, 0, frame)
        
        cv2.line(frame, (0, 50), (w, 50), self.ui_colors['border'], 1)

        cv2.putText(frame, "TEST MODE",
                    (20, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                    self.ui_colors['accent_blue'], 2)
        
        fps_text = f"FPS {fps:.0f}"
        cv2.putText(frame, fps_text,
                    (w - 100, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.5, 
                    self.ui_colors['text_secondary'], 1)

        return frame

    def draw_attendance_ui(self, frame, fps, current_time):
        """Draw modern, clean attendance UI on frame"""
        h, w = frame.shape[:2]

        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 44), self.ui_colors['bg_dark'], -1)
        cv2.addWeighted(overlay, 0.9, frame, 0.1, 0, frame)
        
        cv2.line(frame, (0, 44), (w, 44), self.ui_colors['border'], 1)

        cv2.putText(frame, f"FPS {fps:.0f}",
                    (16, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.45, 
                    self.ui_colors['text_secondary'], 1, cv2.LINE_AA)

        # Display recognized user info
        if self.last_result and (current_time - self.last_result_time) < 4:
            frame = self._draw_result_card(frame, current_time)
        else:
            self.last_result = None
            self.last_result_time = 0

        return frame

    def _draw_result_card(self, frame, current_time):
        """Draw modern result card with Vietnamese text support"""
        try:
            from PIL import Image, ImageDraw, ImageFont
            import numpy as np

            name = self.last_result.get('fullName', 'Unknown')
            position = self.last_result.get('position', 'N/A')
            department = self.last_result.get('department', 'N/A')
            status = self.last_result.get('attendanceStatus', 'N/A')
            check_time = self.last_result.get('checkInTime', '')

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(frame_rgb)
            h, w = frame.shape[:2]

            card_width = 320
            card_height = 115
            card_x = 16
            card_y = h - card_height - 16
            border_radius = 12

            overlay_img = Image.new('RGBA', pil_img.size, (0, 0, 0, 0))
            overlay_draw = ImageDraw.Draw(overlay_img)
            
            overlay_draw.rounded_rectangle(
                [(card_x + 2, card_y + 2), (card_x + card_width + 2, card_y + card_height + 2)],
                radius=border_radius,
                fill=(0, 0, 0, 60)
            )
            overlay_draw.rounded_rectangle(
                [(card_x, card_y), (card_x + card_width, card_y + card_height)],
                radius=border_radius,
                fill=(28, 28, 35, 230)
            )
            
            status_color = (72, 207, 173) if status in ['ON_TIME', 'FULL_TIME'] else (255, 179, 71)
            overlay_draw.rounded_rectangle(
                [(card_x, card_y), (card_x + 4, card_y + card_height)],
                radius=2,
                fill=(*status_color, 255)
            )

            pil_img = Image.alpha_composite(pil_img.convert('RGBA'), overlay_img).convert('RGB')
            draw = ImageDraw.Draw(pil_img)

            try:
                font_name = ImageFont.truetype("arial.ttf", 18)
                font_info = ImageFont.truetype("arial.ttf", 12)
                font_status = ImageFont.truetype("arial.ttf", 13)
            except:
                font_name = font_info = font_status = ImageFont.load_default()

            content_x = card_x + 16

            draw.text(
                (content_x, card_y + 14),
                name,
                font=font_name,
                fill=(255, 255, 255)
            )

            position_dept = f"{position}  •  {department}"
            draw.text(
                (content_x, card_y + 42),
                position_dept,
                font=font_info,
                fill=(158, 158, 168)
            )

            status_display = self._format_status_display(status)
            formatted_time = self._format_check_time(check_time)
            
            draw.text(
                (content_x, card_y + 68),
                status_display,
                font=font_status,
                fill=status_color
            )
            
            if formatted_time:
                draw.text(
                    (content_x, card_y + 88),
                    formatted_time,
                    font=font_info,
                    fill=(120, 120, 130)
                )

            return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

        except Exception as e:
            print(f"Error drawing result card: {e}")
            return self._draw_ascii_fallback(frame, current_time)

    def _draw_ascii_fallback(self, frame, current_time):
        """Modern ASCII fallback design"""
        name = self.last_result.get('fullName', 'Unknown')
        position = self.last_result.get('position', 'N/A')
        department = self.last_result.get('department', 'N/A')
        status = self.last_result.get('attendanceStatus', 'N/A')
        check_time = self.last_result.get('checkInTime', '')

        h, w = frame.shape[:2]

        card_width = 320
        card_height = 110
        card_x = 16
        card_y = h - card_height - 16

        overlay = frame.copy()
        cv2.rectangle(
            overlay,
            (card_x, card_y),
            (card_x + card_width, card_y + card_height),
            self.ui_colors['bg_card'],
            -1
        )
        cv2.addWeighted(overlay, 0.92, frame, 0.08, 0, frame)

        status_color = self.ui_colors['accent_green'] if status in ['ON_TIME', 'FULL_TIME'] else self.ui_colors['accent_orange']
        cv2.rectangle(
            frame,
            (card_x, card_y),
            (card_x + 4, card_y + card_height),
            status_color,
            -1
        )

        content_x = card_x + 16
        name_ascii = self._convert_vietnamese_to_ascii(name)
        
        cv2.putText(
            frame,
            name_ascii,
            (content_x, card_y + 26),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            self.ui_colors['text_primary'],
            1,
            cv2.LINE_AA
        )

        position_ascii = self._convert_vietnamese_to_ascii(position)
        department_ascii = self._convert_vietnamese_to_ascii(department)
        position_dept = f"{position_ascii}  |  {department_ascii}"
        
        cv2.putText(
            frame,
            position_dept,
            (content_x, card_y + 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.4,
            self.ui_colors['text_secondary'],
            1,
            cv2.LINE_AA
        )

        status_display = self._format_status_display(status)
        cv2.putText(
            frame,
            status_display,
            (content_x, card_y + 74),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.45,
            status_color,
            1,
            cv2.LINE_AA
        )

        formatted_time = self._format_check_time(check_time)
        if formatted_time:
            cv2.putText(
                frame,
                formatted_time,
                (content_x, card_y + 96),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.4,
                self.ui_colors['text_secondary'],
                1,
                cv2.LINE_AA
            )

        return frame

    def _format_check_time(self, check_time_str):
        """Format ISO timestamp to clean readable format"""
        try:
            if not check_time_str:
                return ""

            if 'T' in check_time_str:
                date_part, time_part = check_time_str.split('T')
                time_only = time_part.split('.')[0]
                hours_minutes = ':'.join(time_only.split(':')[:2])

                year, month, day = date_part.split('-')
                date_formatted = f"{day}/{month}/{year}"

                return f"{date_formatted}  {hours_minutes}"

            return check_time_str[:16] if check_time_str else ""
        except Exception as e:
            print(f"Error formatting time: {e}")
            return ""

    def _format_status_display(self, status):
        """Format status enum to readable display text"""
        status_map = {
            'ON_TIME': 'On Time',
            'LATE': 'Late',
            'EARLY_LEAVE': 'Early Leave',
            'LATE_EARLY_LEAVE': 'Late & Early Leave',
            'FULL_TIME': 'Full Time',
            'HALF_DAY': 'Half Day',
            'ABSENT': 'Absent'
        }
        return status_map.get(status, status.replace('_', ' ').title())

    def _convert_vietnamese_to_ascii(self, text):
        """Convert Vietnamese characters to ASCII for fallback display"""
        if not text:
            return "Unknown"

        vietnamese_chars = {
            'à': 'a', 'á': 'a', 'ả': 'a', 'ã': 'a', 'ạ': 'a',
            'ă': 'a', 'ằ': 'a', 'ắ': 'a', 'ẳ': 'a', 'ẵ': 'a', 'ặ': 'a',
            'â': 'a', 'ầ': 'a', 'ấ': 'a', 'ẩ': 'a', 'ẫ': 'a', 'ậ': 'a',
            'è': 'e', 'é': 'e', 'ẻ': 'e', 'ẽ': 'e', 'ẹ': 'e',
            'ê': 'e', 'ề': 'e', 'ế': 'e', 'ể': 'e', 'ễ': 'e', 'ệ': 'e',
            'ì': 'i', 'í': 'i', 'ỉ': 'i', 'ĩ': 'i', 'ị': 'i',
            'ò': 'o', 'ó': 'o', 'ỏ': 'o', 'õ': 'o', 'ọ': 'o',
            'ô': 'o', 'ồ': 'o', 'ố': 'o', 'ổ': 'o', 'ỗ': 'o', 'ộ': 'o',
            'ơ': 'o', 'ờ': 'o', 'ớ': 'o', 'ở': 'o', 'ỡ': 'o', 'ợ': 'o',
            'ù': 'u', 'ú': 'u', 'ủ': 'u', 'ũ': 'u', 'ụ': 'u',
            'ư': 'u', 'ừ': 'u', 'ứ': 'u', 'ử': 'u', 'ữ': 'u', 'ự': 'u',
            'ỳ': 'y', 'ý': 'y', 'ỷ': 'y', 'ỹ': 'y', 'ỵ': 'y',
            'đ': 'd',
            'À': 'A', 'Á': 'A', 'Ả': 'A', 'Ã': 'A', 'Ạ': 'A',
            'Ă': 'A', 'Ằ': 'A', 'Ắ': 'A', 'Ẳ': 'A', 'Ẵ': 'A', 'Ặ': 'A',
            'Â': 'A', 'Ầ': 'A', 'Ấ': 'A', 'Ẩ': 'A', 'Ẫ': 'A', 'Ậ': 'A',
            'È': 'E', 'É': 'E', 'Ẻ': 'E', 'Ẽ': 'E', 'Ẹ': 'E',
            'Ê': 'E', 'Ề': 'E', 'Ế': 'E', 'Ể': 'E', 'Ễ': 'E', 'Ệ': 'E',
            'Ì': 'I', 'Í': 'I', 'Ỉ': 'I', 'Ĩ': 'I', 'Ị': 'I',
            'Ò': 'O', 'Ó': 'O', 'Ỏ': 'O', 'Õ': 'O', 'Ọ': 'O',
            'Ô': 'O', 'Ồ': 'O', 'Ố': 'O', 'Ổ': 'O', 'Ỗ': 'O', 'Ộ': 'O',
            'Ơ': 'O', 'Ờ': 'O', 'Ớ': 'O', 'Ở': 'O', 'Ỡ': 'O', 'Ợ': 'O',
            'Ù': 'U', 'Ú': 'U', 'Ủ': 'U', 'Ũ': 'U', 'Ụ': 'U',
            'Ư': 'U', 'Ừ': 'U', 'Ứ': 'U', 'Ử': 'U', 'Ữ': 'U', 'Ự': 'U',
            'Ỳ': 'Y', 'Ý': 'Y', 'Ỷ': 'Y', 'Ỹ': 'Y', 'Ỵ': 'Y',
            'Đ': 'D'
        }

        result = ""
        for char in text:
            result += vietnamese_chars.get(char, char)
        return result

    def process_face_auto(self, face_roi):
        """Process face for attendance - HỖ TRỢ MASK"""
        if self.is_processing:
            return None

        with self.processing_lock:
            self.is_processing = True
            try:
                # ✅ THỬ FULL FACE TRƯỚC
                embedding = self.ai_processor.get_embedding(face_roi, extract_upper=False)
                
                # ✅ NẾU KHÔNG ĐƯỢC → THỬ UPPER FACE (MASK)
                if embedding is None:
                    print("⚠️ Full face failed, trying upper face (mask mode)...")
                    embedding = self.ai_processor.get_embedding(face_roi, extract_upper=True)
                
                # ✅ NẾU VẪN KHÔNG ĐƯỢC → THỬ RESIZE LẠI
                if embedding is None:
                    print("⚠️ Upper face failed, trying enlarged face...")
                    enlarged = cv2.resize(face_roi, (200, 200), interpolation=cv2.INTER_CUBIC)
                    embedding = self.ai_processor.get_embedding(enlarged, extract_upper=True)
                
                if embedding is None:
                    print("❌ All extraction methods failed")
                    return None

                face_vector_b64 = self.ai_processor.encode_vector_to_base64(embedding)
                if face_vector_b64 is None:
                    return None

                # Call API (backend sẽ tự check cả full + upper)
                result = self.api_client.process_attendance(face_vector_b64=face_vector_b64)
                if not result:
                    return None

                # Handle admin override case
                if result.get("isOverridden") == True:
                    name = result.get("fullName", "Employee")
                    code = result.get("employeeCode", "N/A")
                    status = result.get("officialStatus") or result.get("attendanceStatus", "N/A")
                    check_in = result.get("officialCheckInTime") or result.get("checkInTime") or ""
                    check_out = result.get("officialCheckOutTime") or result.get("checkOutTime") or "--"

                    print("=" * 70)
                    print("ADMIN OVERRIDE - DATA LOCKED")
                    print(f"Employee: {name} ({code})")
                    print(f"Status: {status}")
                    print(f"Check-in: {check_in[:16].replace('T', ' ') if check_in else '--'}")
                    print(f"Check-out: {check_out[:16].replace('T', ' ') if check_out != '--' else '--'}")
                    print("=" * 70)

                    display_result = {
                        "fullName": name,
                        "employeeCode": code,
                        "attendanceStatus": status,
                        "checkInTime": check_in,
                        "checkOutTime": check_out,
                        "position": result.get("position", "N/A"),
                        "department": result.get("department", "N/A")
                    }

                    self.last_result = display_result
                    self.last_result_time = time.time()
                    self.audio_manager.play_sound("welcome")
                    return display_result

                # Normal case
                full_name = result.get("fullName", "Employee")
                emp_code = result.get("employeeCode", "N/A")
                status = result.get("attendanceStatus", "Unknown")
                check_in = result.get("checkInTime", "")[11:16] if result.get("checkInTime") else "--"
                check_out = result.get("checkOutTime", "")[11:16] if result.get("checkOutTime") else "--"

                print("=" * 55)
                print("ATTENDANCE SUCCESS (AUTO)")
                print(f"Employee: {full_name} ({emp_code})")
                print(f"Status: {status}")
                print(f"Check-in: {check_in}")
                print(f"Check-out: {check_out}")
                print("=" * 55)

                self.last_result = result
                self.last_result_time = time.time()
                return result

            except Exception as e:
                print(f"Error in process_face_auto: {e}")
                import traceback
                traceback.print_exc()
                return None
            finally:
                self.is_processing = False