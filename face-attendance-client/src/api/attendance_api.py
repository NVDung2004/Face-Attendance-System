import requests
from typing import Optional, Dict, Any, List
from .base_client import BaseAPIClient

class AttendanceAPI(BaseAPIClient):
    """
    Attendance API - Attendance operations for both Admin and Employee
    
    Endpoints from:
    - AttendanceController.java (/api/attendance/*)
    """
    
    # ============ ATTENDANCE PROCESSING ============
    
    def process_attendance(self, employee_code: Optional[str] = None, 
                          face_vector_b64: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Auto Check-in/Check-out using face recognition (Single Camera Mode)
        Backend automatically decides whether it's CHECK-IN or CHECK-OUT
        
        Backend endpoint: POST /api/attendance/process
        From: AttendanceController.java
        
        Args:
            employee_code: Employee code (optional, for manual mode)
            face_vector_b64: Base64 encoded face vector (optional, for face recognition)
            
        Returns:
            Dictionary containing attendance data if successful, None otherwise
        """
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
            
            print(f"-> Response: {response.status_code}")
            
            # Graceful handling for common errors
            if response.status_code in (400, 401, 403, 404):
                try:
                    err = response.json()
                    msg = err.get("error") or err.get("message") or response.text
                except:
                    msg = response.text
                print(f"✗ Attendance failed: {msg}")
                return None
            
            response.raise_for_status()
            data = response.json()
            
            # Extract and format data
            full_name = data.get("fullName", "Unknown Employee")
            emp_code = data.get("employeeCode", "N/A")
            status = data.get("attendanceStatus", "Unknown")
            check_in = data.get("checkInTime")
            check_out = data.get("checkOutTime")
            ot_minutes = data.get("otMinutes", 0)
            work_minutes = data.get("totalWorkingMinutes", 0)
            
            # Format time: HH:MM only
            def fmt(time_str):
                return time_str[11:16] if time_str else "--"
            
            in_time = fmt(check_in)
            out_time = fmt(check_out)
            work_hours = work_minutes // 60
            work_mins = work_minutes % 60
            
            # Beautiful console log
            print("=" * 50)
            print("ATTENDANCE SUCCESS")
            print(f" Employee     : {full_name}")
            print(f" Code         : {emp_code}")
            print(f" Status       : {status}")
            print(f" Check-in     : {in_time}")
            print(f" Check-out    : {out_time}")
            if check_out:
                print(f" Working Time : {work_hours}h {work_mins}m")
                if ot_minutes > 0:
                    print(f" Overtime     : +{ot_minutes} minutes")
            else:
                print(" Status       : Working (Check-out pending)")
            print("=" * 50)
            
            return data
            
        except requests.exceptions.Timeout:
            print("✗ Request timeout - Server not responding")
            return None
        except requests.exceptions.ConnectionError:
            print(f"✗ Connection error - Cannot reach server at {self.BASE_URL}")
            return None
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Attendance failed: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Unexpected error: {e}")
            return None
    
    # ============ FACE REGISTRATION ============
    
    def register_face_vector(self, employee_code, face_vector_b64):
        """
        Register face vector for employee (Admin only)
        
        Args:
            employee_code (str): Employee code
            face_vector_b64 (str): Base64 encoded face vector (128D float32)
        
        Returns:
            bool: Success or failure
        """
        try:
            # CORRECT ENDPOINT
            url = f"{self.BASE_URL}/attendance/admin/register-face"
            
            # CORRECT PAYLOAD KEYS (match FaceRegisterRequestDTO)
            payload = {
                'employeeCode': employee_code,
                'faceVectorBase64': face_vector_b64  # ← FIX: Was 'faceVector', should be 'faceVectorBase64'
            }
            
            headers = self._get_headers()
            
            print(f"\n{'='*70}")
            print(f"📤 REGISTERING FACE VECTOR")
            print(f"{'='*70}")
            print(f"Employee Code: {employee_code}")
            print(f"Vector Length: {len(face_vector_b64)} chars")
            print(f"Endpoint: {url}")
            print(f"Payload keys: {list(payload.keys())}")
            
            # Check token
            if 'Authorization' in headers:
                token_preview = headers['Authorization'][:70]
                print(f"Authorization: {token_preview}...")
            else:
                print(f"⚠️ WARNING: No Authorization header!")
            
            print(f"{'='*70}\n")
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            
            print(f"{'='*70}")
            print(f"📥 SERVER RESPONSE")
            print(f"{'='*70}")
            print(f"Status Code: {response.status_code}")
            print(f"Response Headers: {dict(response.headers)}")
            print(f"Response Body: {response.text}")
            print(f"{'='*70}\n")
            
            if response.status_code == 200 or response.status_code == 204:  # 204 No Content is success
                print(f"✅ Face vector registered successfully!")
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
        
        except requests.exceptions.Timeout:
            print("❌ Request timeout - Server not responding")
            return False
        
        except requests.exceptions.ConnectionError:
            print("❌ Connection error - Cannot reach server")
            return False
        
        except Exception as e:
            print(f"❌ Registration error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    # ============ MANUAL OVERRIDE ============
    
    def manual_override(self, employee_code: str, date: str,
                       check_in_time: Optional[str] = None,
                       check_out_time: Optional[str] = None,
                       status: str = "FULL_TIME",
                       reason: str = "Manual override by Admin") -> Optional[Dict[str, Any]]:
        """
        Admin: Manual attendance override (edit attendance record)
        
        Backend endpoint: POST /api/attendance/admin/override
        From: AttendanceController.java
        
        Args:
            employee_code: Employee code
            date: Date in YYYY-MM-DD format
            check_in_time: Check-in time in HH:MM format (optional)
            check_out_time: Check-out time in HH:MM format (optional)
            status: Attendance status (FULL_TIME, HALF_DAY, ABSENT, etc.)
            reason: Reason for manual override
            
        Returns:
            Dictionary containing updated attendance data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/attendance/admin/override"
        
        payload = {
            "employeeCode": employee_code,
            "date": date,
            "status": status,
            "reason": reason
        }
        
        if check_in_time:
            payload["checkInTime"] = check_in_time
        if check_out_time:
            payload["checkOutTime"] = check_out_time
        
        try:
            print(f"-> [ADMIN] Manual override for {employee_code} on {date}")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Override successful: {data.get('fullName')} - {data.get('attendanceStatus')}")
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Override failed: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    # ============ ATTENDANCE RESET & DELETE ============
    
    def reset_all_today(self) -> bool:
        """
        Admin: Reset all attendance for today
        
        Backend endpoint: POST /api/attendance/admin/reset
        From: AttendanceController.java
        
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.BASE_URL}/attendance/admin/reset"
        
        try:
            print(f"-> Resetting ALL attendance for today...")
            response = requests.post(url, headers=self._get_headers(), timeout=15)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ {data.get('message', 'All attendance reset successfully')}")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Reset failed: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def delete_attendance_log(self, employee_code: str, date: str) -> bool:
        """
        Admin: Delete attendance log completely (hard delete)
        
        Backend endpoint: DELETE /api/attendance/admin/delete-log
        From: AttendanceController.java
        
        Args:
            employee_code: Employee code
            date: Date in YYYY-MM-DD format
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.BASE_URL}/attendance/admin/delete-log"
        payload = {
            "employeeCode": employee_code,
            "date": date
        }
        
        try:
            print(f"-> [ADMIN] Deleting attendance log: {employee_code} - {date}")
            response = requests.delete(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            print(f"✓ Log deleted successfully")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Delete failed: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    # ============ PUBLIC ENDPOINTS ============
    
    def get_today_summary(self) -> List[Dict[str, Any]]:
        """
        Public API: Get today's attendance summary (for reception display)
        No authentication required
        
        Backend endpoint: GET /api/attendance/today-summary
        From: AttendanceController.java
        
        Returns:
            List of employees who checked in today
        """
        url = f"{self.BASE_URL}/attendance/today-summary"
        
        try:
            print("-> Fetching today's attendance summary...")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} employees checked in today")
            
            # Show first 5
            for emp in data[:5]:
                print(f"  • {emp.get('fullName')} ({emp.get('employeeCode')}) - {emp.get('attendanceStatus')}")
            
            if len(data) > 5:
                print(f"  ... and {len(data)-5} more")
            
            return data
            
        except Exception as e:
            print(f"✗ Error: {e}")
            return []
    
    def get_public_dashboard(self) -> Dict[str, Any]:
        """
        Public API: Get dashboard data (for reception TV display)
        No authentication required
        
        Backend endpoint: GET /api/attendance/public/dashboard
        From: AttendanceController.java
        
        Returns:
            Dictionary containing dashboard data
        """
        url = f"{self.BASE_URL}/attendance/public/dashboard"
        
        try:
            print("-> Fetching public dashboard...")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print("=" * 50)
            print("PUBLIC DASHBOARD")
            print(f"Date           : {data.get('date')}")
            print(f"Shift          : {data.get('shiftStart')} - {data.get('shiftEnd')}")
            print(f"Checked-in     : {data.get('checkedInToday')} / {data.get('totalEmployees')}")
            print(f"Absent         : {data.get('absentToday')}")
            print(f"Message        : {data.get('message')}")
            print("=" * 50)
            
            return data
            
        except Exception as e:
            print(f"✗ Error: {e}")
            return {}