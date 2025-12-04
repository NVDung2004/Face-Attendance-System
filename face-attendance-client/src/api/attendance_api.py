"""Attendance API - Handle attendance and face registration"""
import requests
from .base_client import BaseAPIClient

class AttendanceAPI(BaseAPIClient):
    """
    Attendance API Client
    Handles:
    - Face recognition attendance (check-in/out)
    - Face vector registration (admin only, mask support)
    - Manual attendance override
    - Attendance history
    """

    def process_attendance(self, employee_code=None, face_vector_b64=None):
        url = f"{self.BASE_URL}/attendance/process"
        payload = {
            "employeeCode": employee_code if employee_code else None,
            "faceVectorBase64": face_vector_b64
        }
        try:
            print("-> Sending attendance request (Auto Mode)...")
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=20
            )
            if response.status_code == 200:
                data = response.json()
                print(f"✓ Attendance processed successfully")
                print(f"  Employee: {data.get('employeeCode', 'N/A')}")
                print(f"  Name: {data.get('fullName', 'N/A')}")
                print(f"  Action: {data.get('action', 'N/A')}")
                print(f"  Time: {data.get('timestamp', 'N/A')}")
                print(f"  Status: {data.get('status', 'N/A')}")
                return data
            elif response.status_code == 404:
                print(f"❌ Employee not found or face not registered")
                return None
            elif response.status_code == 400:
                print(f"❌ Bad request - Invalid data")
                try:
                    error = response.json()
                    print(f"   Error: {error}")
                except:
                    print(f"   Response: {response.text}")
                return None
            else:
                print(f"❌ Attendance failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
        except Exception as e:
            print(f"❌ Attendance API error: {e}")
            import traceback
            traceback.print_exc()
            return None

    def register_face_vector(self, employee_code, face_vector_b64, upper_face_vector_b64=None):
        """
        Register face vector for employee (Admin only, mask support)
        Args:
            employee_code (str): Employee code
            face_vector_b64 (str): Base64 encoded full face vector (128D float32)
            upper_face_vector_b64 (str, optional): Base64 encoded upper face vector (for mask support)
        Returns:
            bool: Success or failure
        """
        url = f"{self.BASE_URL}/attendance/admin/register-face"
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
            print(f"⚠️ WARNING: No Authorization header!")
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
                print(f"✅ Face vector registered successfully!")
                try:
                    if response.text:
                        result = response.json()
                        if result.get('hasMaskSupport'):
                            print(f"   ✓ Mask recognition: ENABLED")
                        else:
                            print(f"   ✓ Standard recognition only")
                except:
                    pass
                return True
            elif response.status_code == 401:
                print("❌ Unauthorized - Admin login required")
                return False
            elif response.status_code == 403:
                print("❌ Forbidden - Insufficient permissions or invalid token")
                return False
            elif response.status_code == 404:
                print(f"❌ Employee not found: {employee_code}")
                return False
            elif response.status_code == 400:
                print(f"❌ Bad Request - Invalid data")
                try:
                    error_data = response.json()
                    print(f"   Error details: {error_data}")
                except:
                    pass
                return False
            else:
                print(f"❌ Registration failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Registration error: {e}")
            import traceback
            traceback.print_exc()
            return False

    def manual_override(self, employee_code, date, check_in_time=None, check_out_time=None, status=None, reason=None):
        url = f"{self.BASE_URL}/attendance/admin/override"
        payload = {
            'employeeCode': employee_code,
            'date': date
        }
        if check_in_time:
            payload['checkInTime'] = check_in_time
        if check_out_time:
            payload['checkOutTime'] = check_out_time
        if status:
            payload['status'] = status
        if reason:
            payload['reason'] = reason
        try:
            print(f"-> Manual override for {employee_code} on {date}...")
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            if response.status_code == 200:
                print(f"✓ Attendance overridden successfully")
                return True
            else:
                print(f"❌ Override failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Manual override error: {e}")
            return False

    def delete_attendance_log(self, employee_code, date):
        url = f"{self.BASE_URL}/attendance/admin/delete-log"
        params = {
            'employeeCode': employee_code,
            'date': date
        }
        try:
            print(f"-> Deleting attendance log for {employee_code} on {date}...")
            response = requests.delete(
                url,
                headers=self._get_headers(),
                params=params,
                timeout=10
            )
            if response.status_code in [200, 204]:
                print(f"✓ Attendance log deleted successfully")
                return True
            else:
                print(f"❌ Delete failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Delete attendance log error: {e}")
            return False

    def get_attendance_history(self, employee_code=None, start_date=None, end_date=None):
        url = f"{self.BASE_URL}/attendance/history"
        params = {}
        if employee_code:
            params['employeeCode'] = employee_code
        if start_date:
            params['startDate'] = start_date
        if end_date:
            params['endDate'] = end_date
        try:
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                timeout=10
            )
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Get history failed: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Get attendance history error: {e}")
            return None

    def get_public_dashboard(self):
        url = f"{self.BASE_URL}/attendance/public/dashboard"
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return None
        except Exception as e:
            print(f"❌ Get public dashboard error: {e}")
            return None