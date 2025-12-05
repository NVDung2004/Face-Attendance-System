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
    
    def get_embedding(self, face_image, extract_upper=False):
        """Extract face embedding - DÙNG DEEPFACE CHO MASK"""
        try:
            original_face = face_image.copy()
            
            if extract_upper:
                h, w = face_image.shape[:2]
                upper_h = int(h * 0.80)  # Tăng từ 0.72 → 0.80
                face_image = face_image[0:upper_h, :]
                
                if face_image.shape[0] < 110:
                    face_image = cv2.resize(face_image, (170, 170), interpolation=cv2.INTER_CUBIC)
                
                print("Upper face embedding (mask-ready) - using 80% crop")
            
            # ✅ SỬ DỤNG DEEPFACE (nhận diện mask tốt hơn)
            try:
                from deepface import DeepFace
                
                result = DeepFace.represent(
                    face_image, 
                    model_name="Facenet",  
                    enforce_detection=False,  #  extract khi che mặt
                    detector_backend='skip'    # Bỏ qua detection, dùng ảnh crop sẵn
                )
                
                embedding = np.array(result[0]["embedding"], dtype=np.float32)
                
                # Normalize
                norm = np.linalg.norm(embedding)
                if norm > 0:
                    embedding = embedding / norm
                
                if extract_upper:
                    print("Upper face embedding (mask-ready) SUCCESS")
                
                return embedding
            
            except Exception as deepface_error:
                print(f"DeepFace error: {deepface_error}")
                
            
                face_resized = cv2.resize(face_image, (160, 160))
                face_rgb = cv2.cvtColor(face_resized, cv2.COLOR_BGR2RGB)
                
                encodings = face_recognition.face_encodings(face_rgb)
                
                if len(encodings) > 0:
                    embedding = encodings[0]
                    if len(embedding) == 128:
                        if extract_upper:
                            print("Upper face embedding (face_recognition fallback) SUCCESS")
                        return embedding
                
                # FALLBACK 2: Enlarged face
                if extract_upper:
                    print("Upper face failed → trying enlarged full face")
                    enlarged = cv2.resize(original_face, (180, 180))
                    enlarged_rgb = cv2.cvtColor(enlarged, cv2.COLOR_BGR2RGB)
                    fallback_encodings = face_recognition.face_encodings(enlarged_rgb)
                    
                    if len(fallback_encodings) > 0 and len(fallback_encodings[0]) == 128:
                        print("Fallback upper embedding SUCCESS")
                        return fallback_encodings[0]
                
                print("No face encoding found")
                return None
                
        except Exception as e:
            print(f"Embedding error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def encode_vector_to_base64(self, embedding):
        """Encode face vector to base64 for Java backend (float32, little-endian)"""
        try:
            if embedding is None:
                print(f"❌ Embedding is None!")
                return None
            
            # Convert to numpy array if needed
            if not isinstance(embedding, np.ndarray):
                embedding = np.array(embedding, dtype=np.float64)
            
            # DEBUG: Print input info
            print(f"\n{'='*60}")
            print(f"🔍 ENCODING DEBUG")
            print(f"{'='*60}")
            print(f"Input vector type: {type(embedding)}")
            print(f"Input vector shape: {embedding.shape}")
            print(f"Input vector dtype: {embedding.dtype}")
            print(f"Input vector dimensions: {len(embedding)}")
            
            # Validate shape
            if embedding.ndim != 1 or len(embedding) != 128:
                print(f"❌ Wrong vector shape: {embedding.shape} (expected: (128,))")
                return None
            
            # CRITICAL: Convert to float32 (Java uses 4-byte float)
            embedding_float32 = embedding.astype(np.float32)
            
            print(f"\nAfter conversion to float32:")
            print(f"  - dtype: {embedding_float32.dtype}")
            print(f"  - shape: {embedding_float32.shape}")
            print(f"  - first 5 values: {embedding_float32[:5]}")
            
            # Convert to bytes (little-endian to match Java ByteOrder.LITTLE_ENDIAN)
            # Method 1: Using tobytes() with explicit byte order
            vector_bytes = embedding_float32.astype('<f4').tobytes()
            
            # Validate byte size
            expected_size = 128 * 4  # 128 floats × 4 bytes = 512 bytes
            actual_size = len(vector_bytes)
            
            print(f"\nByte conversion:")
            print(f"  - Expected size: {expected_size} bytes")
            print(f"  - Actual size: {actual_size} bytes")
            print(f"  - First 20 bytes (hex): {vector_bytes[:20].hex()}")
            
            if actual_size != expected_size:
                print(f"❌ Wrong byte size! Expected {expected_size}, got {actual_size}")
                return None
            
            # Encode to base64
            b64_string = base64.b64encode(vector_bytes).decode('utf-8')
            
            print(f"\nBase64 encoding:")
            print(f"  - Base64 length: {len(b64_string)} chars")
            print(f"  - Expected base64 length: ~{(expected_size * 4 // 3)} chars")
            print(f"  - Base64 preview: {b64_string[:100]}...")
            
            # CRITICAL: Test decode to verify correctness
            print(f"\n🧪 Verification test:")
            try:
                # Decode back
                test_bytes = base64.b64decode(b64_string)
                print(f"  - Decoded bytes length: {len(test_bytes)}")
                
                # Convert back to float32 array
                test_vector = np.frombuffer(test_bytes, dtype=np.float32)
                print(f"  - Decoded vector shape: {test_vector.shape}")
                print(f"  - Decoded first 5 values: {test_vector[:5]}")
                
                # Compare with original
                is_match = np.allclose(embedding_float32, test_vector, rtol=1e-5)
                print(f"  - Vectors match: {is_match}")
                
                if not is_match:
                    print(f"❌ Verification failed! Decoded vector doesn't match original!")
                    print(f"  Original: {embedding_float32[:5]}")
                    print(f"  Decoded:  {test_vector[:5]}")
                    return None
                
                print(f"✅ Verification passed!")
                
            except Exception as verify_error:
                print(f"❌ Verification error: {verify_error}")
                return None
            
            print(f"{'='*60}\n")
            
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