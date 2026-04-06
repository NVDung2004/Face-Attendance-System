import requests
import base64
import numpy as np
from .base_client import BaseAPIClient

class FaceAPI(BaseAPIClient):
    def delete_face_vector(self, employee_code):
        """Delete face registration for a user by employee_code"""
        url = f"{self.BASE_URL}/admin/delete-face"
        payload = {
            'employeeCode': employee_code
        }
        headers = self._get_headers()
        print(f"\n{'='*70}")
        print(f"🗑️ DELETING FACE VECTOR")
        print(f"{'='*70}")
        print(f"Employee Code: {employee_code}")
        print(f"Endpoint: {url}")
        print(f"Payload: {payload}")
        print(f"{'='*70}\n")
        try:
            response = requests.post(url, json=payload, headers=headers, timeout=20)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text}")
            if response.status_code in [200, 204]:
                print(f" Face vector deleted successfully!")
                return True
            elif response.status_code == 404:
                print(f" Employee not found: {employee_code}")
                return False
            else:
                print(f" Delete failed: {response.status_code}")
                return False
        except Exception as e:
            print(f" Delete error: {e}")
            import traceback
            traceback.print_exc()
            return False


    def register_face_vector(self, employee_code, face_vector_b64, upper_face_vector_b64=None):
        url = f"{self.BASE_URL}/admin/register-face"
        payload = {
            'employeeCode': employee_code,
            'faceVectorBase64': face_vector_b64
        }
        if upper_face_vector_b64:
            payload['upperFaceVector'] = upper_face_vector_b64

        headers = self._get_headers()
        print(f"\n{'='*70}")
        print(f"📤 REGISTERING FACE VECTOR")
        print(f"{'='*70}")
        print(f"Employee Code: {employee_code}")
        print(f"Full face vector length: {len(face_vector_b64)} chars")
        if upper_face_vector_b64:
            print(f"Upper face vector length: {len(upper_face_vector_b64)} chars (mask-ready)")
            print(f"🎭 Mask recognition: ENABLED")
        else:
            print(f"🎭 Mask recognition: DISABLED")
        print(f"Endpoint: {url}")
        print(f"Payload keys: {list(payload.keys())}")
        if 'Authorization' in headers:
            token_preview = headers['Authorization'][:70]
            print(f"Authorization: {token_preview}...")
        else:
            print(f" WARNING: No Authorization header!")
        print(f"{'='*70}\n")

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            print(f"{'='*70}")
            print(f"📥 SERVER RESPONSE")
            print(f"{'='*70}")
            print(f"Status Code: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            print(f"Response Body: {response.text}")
            print(f"{'='*70}\n")
            if response.status_code in [200, 204]:
                print(f" Face vector registered successfully!")
                try:
                    if response.text:
                        result = response.json()
                        if result.get('hasMaskSupport'):
                            print(f"    Mask recognition: ENABLED")
                        else:
                            print(f"    Standard recognition only")
                except:
                    pass
                return True
            elif response.status_code == 401:
                print(" Unauthorized - Admin login required")
                return False
            elif response.status_code == 403:
                print(" Forbidden - Insufficient permissions or invalid token")
                return False
            elif response.status_code == 404:
                print(f" Employee not found: {employee_code}")
                return False
            elif response.status_code == 400:
                print(f" Bad Request - Invalid data")
                try:
                    error_data = response.json()
                    print(f"   Error details: {error_data}")
                except:
                    pass
                return False
            else:
                print(f" Registration failed: {response.status_code}")
                return False
        except Exception as e:
            print(f" Registration error: {e}")
            import traceback
            traceback.print_exc()
            return False

    #  TIER 2: Persistent Cache Methods
    def get_embedding_from_db(self, employee_code):
        """
        Get face embedding from DB for employee
        Returns: numpy array embedding or None
        """
        try:
            url = f"{self.BASE_URL}/face/get-embedding"
            payload = {'employeeCode': employee_code}
            headers = self._get_headers()
            
            response = requests.get(url, params=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('faceVectorBase64'):
                    # Decode base64 → numpy array
                    embedding_bytes = base64.b64decode(data['faceVectorBase64'])
                    embedding = np.frombuffer(embedding_bytes, dtype=np.float32)
                    return embedding
            return None
        except Exception as e:
            print(f"[CACHE] Error getting embedding from DB: {e}")
            return None
    
    def get_all_embeddings_from_db(self):
        """
        Load ALL embeddings from DB on startup
        Returns: dict {employee_code: embedding}
        """
        try:
            url = f"{self.BASE_URL}/face/get-all-embeddings"
            headers = self._get_headers()
            
            response = requests.get(url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                embeddings_dict = {}
                
                if isinstance(data, list):
                    for item in data:
                        emp_code = item.get('employeeCode')
                        if emp_code and item.get('faceVectorBase64'):
                            embedding_bytes = base64.b64decode(item['faceVectorBase64'])
                            embedding = np.frombuffer(embedding_bytes, dtype=np.float32)
                            embeddings_dict[emp_code] = embedding
                
                print(f" Loaded {len(embeddings_dict)} embeddings from DB")
                return embeddings_dict
            return {}
        except Exception as e:
            print(f"[CACHE] Error loading embeddings from DB: {e}")
            return {}
    
    def save_embedding_to_db(self, employee_code, face_vector_b64):
        """
        Save embedding to DB
        Returns: True if success
        """
        try:
            url = f"{self.BASE_URL}/admin/register-face"
            payload = {
                'employeeCode': employee_code,
                'faceVectorBase64': face_vector_b64
            }
            headers = self._get_headers()
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            if response.status_code in [200, 204]:
                print(f" Saved embedding for {employee_code}")
                return True
            return False
        except Exception as e:
            print(f"[CACHE] Error saving embedding to DB: {e}")
            return False