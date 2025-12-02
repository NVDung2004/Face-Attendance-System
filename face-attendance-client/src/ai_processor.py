import cv2
import face_recognition
import numpy as np
import base64
from tensorflow.keras.models import load_model
import mediapipe as mp

class AIProcessor:
    """AI Processing with HYBRID face detection (MediaPipe + Haar Cascade)"""
    
    def __init__(self):
        print("🔄 Pre-loading Facenet model (128D - Industry Standard)...")
        
        # Load Facenet model
        try:
            self.facenet_model = load_model('models/facenet_keras_128.h5', compile=False)
            print("✓ Facenet model loaded (128D - Optimal for real-time)")
            print("  - Accuracy: 95-99% (Industry standard)")
            print("  - Size: 512 bytes (4x faster than 512D)")
        except Exception as e:
            print(f"⚠ Warning: Could not load Facenet model: {e}")
            self.facenet_model = None
        
        # ========== HYBRID DETECTION: MediaPipe + Haar Cascade ==========
        
        # Method 1: MediaPipe (Primary - detect with mask)
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detector = self.mp_face_detection.FaceDetection(
            model_selection=1,  # 0: short range (<2m), 1: full range (2-5m)
            min_detection_confidence=0.5
        )
        
        # Method 2: Haar Cascade (Backup - fast fallback)
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        self.face_cascade = cv2.CascadeClassifier(cascade_path)
        
        # Frame skipping
        self.frame_skip = 2
        self.frame_counter = 0
        self.last_faces = []
        
        # Detection stats
        self.mediapipe_count = 0
        self.haar_count = 0
        
        print("✓ AIProcessor initialized")
        print("  - Detection: HYBRID (MediaPipe + Haar Cascade)")
        print("  - MediaPipe: Mask-friendly, wide angle")
        print("  - Haar Cascade: Fast backup for edge cases")
    
    def detect_face(self, frame):
        """HYBRID: MediaPipe first, Haar Cascade backup"""
        self.frame_counter += 1
        
        # Frame skipping for 60fps → 30fps processing
        if self.frame_counter % self.frame_skip != 0:
            return self.last_faces
        
        try:
            h, w = frame.shape[:2]
            
            # ========== METHOD 1: MediaPipe (Primary) ==========
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.face_detector.process(rgb)
            
            if results.detections:
                faces = []
                for detection in results.detections:
                    # Get bounding box
                    bbox = detection.location_data.relative_bounding_box
                    x = int(bbox.xmin * w)
                    y = int(bbox.ymin * h)
                    box_w = int(bbox.width * w)
                    box_h = int(bbox.height * h)
                    
                    # Expand box 20% for better face coverage
                    padding = int(box_w * 0.2)
                    x1 = max(0, x - padding)
                    y1 = max(0, y - padding)
                    x2 = min(w, x + box_w + padding)
                    y2 = min(h, y + box_h + padding)
                    
                    face_roi = frame[y1:y2, x1:x2]
                    
                    # Only accept faces >= 80x80
                    if face_roi.shape[0] >= 80 and face_roi.shape[1] >= 80:
                        faces.append(face_roi)
                
                if faces:
                    self.mediapipe_count += 1
                    self.last_faces = faces
                    return faces
            
            # ========== METHOD 2: Haar Cascade (Backup) ==========
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Apply histogram equalization for better lighting
            gray = cv2.equalizeHist(gray)
            
            face_rects = self.face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=4,
                minSize=(60, 60),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            if len(face_rects) > 0:
                faces = []
                for (x, y, face_w, face_h) in face_rects:
                    # Expand box
                    padding = int(face_w * 0.2)
                    x1 = max(0, x - padding)
                    y1 = max(0, y - padding)
                    x2 = min(w, x + face_w + padding)
                    y2 = min(h, y + face_h + padding)
                    
                    face_roi = frame[y1:y2, x1:x2]
                    
                    if face_roi.shape[0] >= 80 and face_roi.shape[1] >= 80:
                        faces.append(face_roi)
                
                if faces:
                    self.haar_count += 1
                    self.last_faces = faces
                    return faces
            
            return []
            
        except Exception as e:
            print(f"Hybrid detection error: {e}")
            return []
    
    def get_embedding(self, face_image):
        """Extract 128D face embedding using face_recognition"""
        try:
            # Resize nếu quá lớn
            max_size = 300
            h, w = face_image.shape[:2]
            if max(h, w) > max_size:
                scale = max_size / max(h, w)
                face_image = cv2.resize(face_image, (int(w*scale), int(h*scale)))
            
            # Convert BGR to RGB
            rgb = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
            
            # Get 128D embedding
            encodings = face_recognition.face_encodings(rgb, num_jitters=1)
            
            if len(encodings) > 0:
                embedding = encodings[0]
                
                # DEBUG: Print embedding info
                print(f"🔍 Embedding dimensions: {len(embedding)}")
                print(f"🔍 Embedding dtype: {embedding.dtype}")
                
                # VALIDATE: Must be exactly 128
                if len(embedding) != 128:
                    print(f"❌ Wrong embedding size: {len(embedding)}, expected 128")
                    return None
                
                return embedding
            
            print("❌ No face encoding found")
            return None
            
        except Exception as e:
            print(f"❌ Embedding error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def encode_vector_to_base64(self, embedding):
        """Encode face vector to base64 string"""
        try:
            if embedding is None:
                return None
            
            # DEBUG: Print vector info
            print(f"🔍 Vector dimensions: {len(embedding)}")
            print(f"🔍 Vector dtype: {embedding.dtype}")
            print(f"🔍 Vector shape: {embedding.shape}")
            
            # Ensure float32
            if embedding.dtype != np.float32:
                embedding = embedding.astype(np.float32)
            
            # Convert to bytes
            vector_bytes = embedding.tobytes()
            
            # DEBUG: Print byte size
            expected_size = 128 * 4  # 128 floats × 4 bytes = 512 bytes
            print(f"🔍 Byte size: {len(vector_bytes)} (expected: {expected_size})")
            
            if len(vector_bytes) != expected_size:
                print(f"❌ Wrong byte size!")
                return None
            
            # Encode to base64
            b64_string = base64.b64encode(vector_bytes).decode('utf-8')
            
            print(f"🔍 Base64 length: {len(b64_string)}")
            print(f"🔍 Base64 preview: {b64_string[:50]}...")
            
            return b64_string
            
        except Exception as e:
            print(f"❌ Encoding error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def print_detection_stats(self):
        """Print hybrid detection statistics"""
        total = self.mediapipe_count + self.haar_count
        if total > 0:
            mp_percent = (self.mediapipe_count / total) * 100
            haar_percent = (self.haar_count / total) * 100
            
            print("=" * 50)
            print("HYBRID DETECTION STATS")
            print(f"  MediaPipe : {self.mediapipe_count:4d} detections ({mp_percent:5.1f}%)")
            print(f"  Haar      : {self.haar_count:4d} detections ({haar_percent:5.1f}%)")
            print(f"  Total     : {total:4d} detections")
            print("=" * 50)