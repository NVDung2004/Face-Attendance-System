import requests
import json
from typing import Optional, Dict, Any
from datetime import datetime, date

class APIClient:
    def __init__(self, base_url="http://localhost:8080/api"):
        self.BASE_URL = base_url
        self.access_token = None
        self.refresh_token = None
        self.user_role = None
        self.employee_code = None
        self.full_name = None
        self.position = None
        self.department = None
        self.user_id = None
    
    def _get_headers(self):
        """Tạo header cho các request được bảo vệ (sử dụng Access Token)"""
        headers = {'Content-Type': 'application/json'}
        if self.access_token:
            headers['Authorization'] = f'Bearer {self.access_token}'
        return headers

    # ============ LOGIN ============
    def login(self, login_id: str, password: str) -> bool:
        """Generic login - auto detect admin or employee"""
        url = f"{self.BASE_URL}/admin/auth/login"
        payload = {
            "loginId": login_id,
            "password": password
        }
        
        try:
            print(f"-> Calling LOGIN API at {url}")
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            self.access_token = data.get('token')
            self.refresh_token = data.get('refreshToken')
            self.user_role = data.get('role', 'ADMIN')
            self.employee_code = data.get('employeeCode')
            self.full_name = data.get('fullName')
            self.department = data.get('department', 'Administration')
            self.position = data.get('position', 'Administrator')
            
            print(f"✓ Login successful. Role: {self.user_role}")
            return True
            
        except requests.exceptions.Timeout:
            print(f"✗ Login timeout: Server not responding")
            return False
        except requests.exceptions.ConnectionError:
            print(f"✗ Connection error: Cannot reach server at {self.BASE_URL}")
            return False
        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.reason if e.response else str(e)
            print(f"✗ Login failed (HTTP {e.response.status_code}): {error_msg}")
            return False
        except Exception as e:
            print(f"✗ An error occurred during login: {e}")
            return False

    def login_admin(self, login_id: str, password: str) -> bool:
        """Admin login"""
        url = f"{self.BASE_URL}/admin/auth/login"
        
        payload = {
            "loginId": login_id,
            "password": password
        }
        
        try:
            print(f"-> Calling ADMIN LOGIN API at {url}")
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            self.access_token = data.get('token')
            self.refresh_token = data.get('refreshToken')
            self.user_role = data.get('role', 'ADMIN')
            self.employee_code = data.get('employeeCode')
            self.full_name = data.get('fullName')
            self.department = data.get('department', 'Administration')
            self.position = data.get('position', 'Administrator')
            
            print(f"✓ Admin login successful")
            print(f"  Token: {self.access_token[:30] if self.access_token else 'None'}...")
            return True
            
        except requests.exceptions.Timeout:
            print("✗ Login timeout")
            return False
        except requests.exceptions.HTTPError as e:
            print(f"✗ Admin login failed (HTTP {e.response.status_code})")
            try:
                print(f"   Response: {e.response.json()}")
            except:
                print(f"   Response: {e.response.text}")
            return False
        except Exception as e:
            print(f"✗ Login error: {e}")
            return False

    def login_employee(self, login_id: str, password: str) -> bool:
        """Employee login"""
        url = f"{self.BASE_URL}/user/auth/login"
        
        payload = {
            "loginId": login_id,
            "password": password
        }
        
        try:
            print(f"-> Calling EMPLOYEE LOGIN API at {url}")
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            self.access_token = data.get('token')
            self.refresh_token = data.get('refreshToken')
            self.user_role = data.get('role', 'EMPLOYEE')
            self.employee_code = data.get('employeeCode')
            self.full_name = data.get('fullName')
            self.department = data.get('department', 'Unknown Department')
            self.position = data.get('position', 'Employee')
            
            print(f"✓ Employee login successful")
            print(f"  Employee: {self.employee_code} - {self.full_name}")
            return True
            
        except requests.exceptions.Timeout:
            print("✗ Login timeout")
            return False
        except requests.exceptions.HTTPError as e:
            print(f"✗ Employee login failed (HTTP {e.response.status_code}): Bad credentials")
            return False
        except Exception as e:
            print(f"✗ Login error: {e}")
            self.employee_code = None
            self.full_name = None
            return False

    def logout(self) -> None:
        """Xóa token"""
        self.access_token = None
        self.refresh_token = None
        self.user_role = None
        self.employee_code = None
        self.full_name = None
        self.department = None
        self.position = None
        print("✓ Logged out successfully")

    # ============ ATTENDANCE - AUTO ============
    def process_attendance(self, employee_code: str = None, face_vector_b64: str = None) -> dict:
            """
            Auto Check-in / Check-out using face recognition (Single Camera Mode)
            Backend automatically decides whether it's CHECK-IN or CHECK-OUT
            """
            url = f"{self.BASE_URL}/attendance/process"

            payload = {
                "employeeCode": employee_code if employee_code else None,
                "faceVectorBase64": face_vector_b64
                # No need for operationType → backend handles it intelligently
            }

            try:
                print("Sending attendance request (Auto Mode)...")

                response = requests.post(
                    url,
                    headers=self._get_headers(),
                    json=payload,
                    timeout=20
                )

                print(f"Response: {response.status_code}")

                # Graceful handling for common errors
                if response.status_code in (400, 401, 403, 404):
                    try:
                        err = response.json()
                        msg = err.get("error") or err.get("message") or response.text
                    except:
                        msg = response.text
                    print(f"Attendance failed: {msg}")
                    return None

                response.raise_for_status()
                data = response.json()

                # Extract and format data beautifully for English UI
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

                # Beautiful console log (perfect for debugging + demo video)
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
                print("ERROR: Request timeout – Server not responding")
                return None
            except requests.exceptions.ConnectionError:
                print("ERROR: Cannot connect to server. Is backend running on http://localhost:8080 ?")
                return None
            except requests.exceptions.HTTPError as e:
                try:
                    msg = e.response.json().get("error") or e.response.text
                except:
                    msg = str(e)
                print(f"ERROR: Attendance failed – {msg}")
                return None
            except Exception as e:
                print(f"UNEXPECTED ERROR: {e}")
                return None

    # ============ FACE REGISTRATION ============
    def register_face_vector(self, employee_code: str, face_vector_b64: str) -> bool:
        """Register face vector for employee"""
        url = f"{self.BASE_URL}/attendance/admin/register-face"
        
        payload = {
            "employeeCode": employee_code,
            "faceVectorBase64": face_vector_b64
        }
        
        try:
            print(f"-> Registering face for {employee_code}...")
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=15
            )
            response.raise_for_status()
            
            print(f"✓ Face registered successfully for {employee_code}")
            return True

        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Registration failed: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Registration failed: {e}")
            return False

    # ============ SHIFT TIME ============
    def set_shift_time(self, start_time: str, end_time: str) -> bool:
        """Set global shift time for all employees"""
        url = f"{self.BASE_URL}/attendance/admin/set-shift-time"
        
        payload = {
            "startTime": start_time,
            "endTime": end_time
        }
        
        try:
            print(f"-> Setting shift time: {start_time} - {end_time}...")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            print(f"✓ {data.get('message')}")
            return True
        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False

    def get_public_shift_time(self) -> dict:
        """Get current shift time - PUBLIC (no login required)"""
        url = f"{self.BASE_URL}/attendance/shift-time"
        
        try:
            print(f"-> Getting public shift time from {url}...")
            response = requests.get(
                url,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            
            print(f"-> Response status: {response.status_code}")
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Public shift time retrieved:")
            print(f"  Start time: {data.get('startTime')}")
            print(f"  End time: {data.get('endTime')}")
            print(f"  Status: {data.get('status')}")
            print(f"  Last updated: {data.get('updatedAt')}")
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f"✗ HTTP Error: {e.response.status_code}")
            if hasattr(e, 'response'):
                print(f"✗ Response: {e.response.text}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None

    def get_current_shift_time(self) -> dict:
        """Get current shift time configuration - Admin only"""
        url = f"{self.BASE_URL}/attendance/admin/shift-time"
        
        try:
            print(f"-> Getting admin shift time...")
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Admin shift time retrieved:")
            print(f"  Start time: {data.get('startTime')}")
            print(f"  End time: {data.get('endTime')}")
            print(f"  Last updated: {data.get('updatedAt')}")
            print(f"  Config ID: {data.get('id')}")
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f"✗ Error getting admin shift time: {e.response.status_code}")
            # Fallback to public endpoint
            return self.get_public_shift_time()
        except Exception as e:
            print(f"✗ Error: {e}")
            return self.get_public_shift_time()

    def update_shift_and_recalculate(self, start_time: str, end_time: str) -> bool:
        """Set shift time and optionally recalculate today's attendance"""
        try:
            # Step 1: Update shift time
            if not self.set_shift_time(start_time, end_time):
                return False
            
            # Step 2: Ask if want to recalculate (for future implementation)
            print(f"✓ Shift time updated to {start_time} - {end_time}")
            print(f"ℹ️ Note: Existing attendance records may need manual recalculation")
            print(f"ℹ️ Use 'Reset Single Employee' function if needed")
            
            return True
            
        except Exception as e:
            print(f"✗ Error in update_shift_and_recalculate: {e}")
            return False

    # API MỚI 1: Admin sửa tay chấm công (THAY THẾ HOÀN HẢO cho set-time)
    def manual_override(self, employeeCode: str, date: str, 
                       checkInTime: str = None, checkOutTime: str = None,
                       status: str = "FULL_TIME", reason: str = "Sửa tay bởi Admin") -> dict:
        """Admin: Sửa tay chấm công - ĐÃ SỬA ĐÚNG TÊN FIELD CHO BACKEND"""
        url = f"{self.BASE_URL}/attendance/admin/override"
        
        payload = {
            "employeeCode": employeeCode,   # ĐÚNG TÊN backend nhận
            "date": date,
            "status": status,
            "reason": reason
        }
        if checkInTime:
            payload["checkInTime"] = checkInTime
        if checkOutTime:
            payload["checkOutTime"] = checkOutTime

        try:
            print(f"[ADMIN] Đang sửa tay chấm công cho {employeeCode} ngày {date}")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=15)
            response.raise_for_status()
            data = response.json()
            print(f"THÀNH CÔNG: {data.get('fullName')} - {data.get('attendanceStatus')}")
            return data
        except requests.exceptions.HTTPError as e:
            try:
                err = e.response.json().get("error", "Lỗi không xác định")
            except:
                err = e.response.text if e.response else str(e)
            print(f"LỖI: {err}")
            return None
        except Exception as e:
            print(f"LỖI KẾT NỐI: {e}")
            return None

    # API MỚI 2: Lấy tổng hợp hôm nay – cho màn hình lớn ở cổng
    def get_today_summary(self) -> list:
        """Public API - Không cần đăng nhập - Dùng cho TV, LED ở cổng"""
        url = f"{self.BASE_URL}/attendance/today-summary"
        try:
            print("-> Lấy tổng hợp chấm công hôm nay (màn hình lớn)...")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            print(f"SUCCESS: {len(data)} nhân viên đã check-in hôm nay")
            for emp in data[:5]:  # Chỉ hiện 5 người đầu cho đẹp
                print(f"   • {emp.get('fullName')} ({emp.get('employeeCode')}) - {emp.get('attendanceStatus')}")
            if len(data) > 5:
                print(f"   ... và {len(data)-5} người khác")
            return data
        except Exception as e:
            print(f"FAILED: Không lấy được today-summary: {e}")
            return [] 

    # ============ ATTENDANCE - RESET ============
    def delete_attendance_log(self, employee_code: str, date: str) -> bool:
        """Admin: Xóa hoàn toàn log chấm công (khi cần làm lại từ đầu)"""
        url = f"{self.BASE_URL}/attendance/admin/delete-log"
        payload = {
            "employeeCode": employee_code,
            "date": date  # YYYY-MM-DD
        }
        try:
            print(f"-> [ADMIN] Xóa log chấm công: {employee_code} - {date}")
            response = requests.delete(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            print("SUCCESS: Đã xóa log thành công")
            return True
        except Exception as e:
            print(f"FAILED: Xóa log thất bại: {e}")
            return False
    def get_public_dashboard(self) -> dict:
        """Public - Không cần token - Cho TV sảnh lễ tân"""
        url = f"{self.BASE_URL}/attendance/public/dashboard"
        try:
            print("-> Lấy dashboard công khai...")
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            print("="*50)
            print("DASHBOARD CÔNG KHAI")
            print(f"Ngày           : {data.get('date')}")
            print(f"Ca làm việc    : {data.get('shiftStart')} - {data.get('shiftEnd')}")
            print(f"Đã check-in    : {data.get('checkedInToday')} / {data.get('totalEmployees')}")
            print(f"Vắng mặt       : {data.get('absentToday')}")
            print(f"Thông báo      : {data.get('message')}")
            print("="*50)
            return data
        except Exception as e:
            print(f"Lỗi lấy dashboard: {e}")
            return {}    

    def reset_all_today(self) -> bool:
        """Admin: Reset all attendance for today"""
        url = f"{self.BASE_URL}/attendance/admin/reset"
        
        try:
            print(f"-> Resetting ALL attendance for today...")
            response = requests.post(
                url,
                headers=self._get_headers(),
                timeout=15
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ {data.get('message', 'All attendance reset successfully')}")
            return True
            
        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error resetting all attendance: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False

    # ============ ADMIN ATTENDANCE MANAGEMENT ============
    def set_single_attendance(self, employee_code: str, date_str: str, att_type: str) -> bool:
        """Admin: Set attendance for single employee using backend endpoint"""
        # Use existing set_attendance_time method
        if att_type == "PRESENT":
            result = self.set_attendance_time(employee_code, date_str, "08:00", "17:00")
            return result is not None
        elif att_type == "ABSENT":
            # Use reset to clear any existing record
            self.reset_single_employee(employee_code)
            print(f"✓ Set {employee_code} as ABSENT for {date_str}")
            return True
        else:  # LEAVE
            # Use reset to clear any existing record  
            self.reset_single_employee(employee_code)
            print(f"✓ Set {employee_code} as LEAVE for {date_str}")
            return True

    def set_bulk_attendance(self, employee_codes: list, date_str: str, att_type: str) -> bool:
        """Admin: Set attendance for multiple employees"""
        if att_type == "PRESENT":
            # Use bulk endpoint
            result = self.set_attendance_time_bulk(date_str, "08:00", "17:00")
            return result is not None
        else:
            # Individual processing for ABSENT/LEAVE
            success_count = 0
            for emp_code in employee_codes:
                if self.set_single_attendance(emp_code, date_str, att_type):
                    success_count += 1
            
            print(f"✓ Successfully set {att_type} for {success_count}/{len(employee_codes)} employees")
            return success_count == len(employee_codes)

    # ============ PASSWORD MANAGEMENT (MOCK) ============
    def admin_reset_password(self, employee_code: str, new_password: str) -> bool:
        """Admin: Reset employee password (MOCK - backend endpoint not available)"""
        print(f"🧪 MOCK: Admin resetting password for {employee_code}")
        import time
        time.sleep(1)
        return True

    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """Change password (MOCK - backend endpoint not available)"""
        print(f"🧪 MOCK: Changing password for {user_id}")
        import time
        time.sleep(1)
        return True

    # ============ LEAVE REQUEST ============
    def request_leave(self, leave_date: str, leave_type: str, reason: str = None) -> dict:
        """Employee request leave - REQUIRES AUTHENTICATION"""
        url = f"{self.BASE_URL}/leave/request"
        
        payload = {
            "leaveDate": leave_date,
            "leaveType": leave_type,
            "reason": reason
        }
        
        try:
            print(f"-> Requesting leave: {leave_type} on {leave_date}")
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Leave request submitted")
            print(f"  Status: {data.get('status')}")
            print(f"  Type: {data.get('leaveType')}")
            print(f"  Date: {data.get('leaveDate')}")
            return data

        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None

    # ============ LEAVE - ADMIN ============
    def get_pending_leaves(self) -> list:
        """Admin: Get pending leave requests"""
        url = f"{self.BASE_URL}/leave/pending"
        
        try:
            print(f"-> Fetching pending leave requests...")
            
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} pending requests")
            print(data)
            return data

        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None

    def approve_leave(self, leave_id: int, note: str = None) -> bool:
        """Admin: Approve leave request"""
        url = f"{self.BASE_URL}/leave/approve/{leave_id}"
        
        try:
            print(f"-> Approving leave id: {leave_id}")
            response = requests.post(
                url,
                headers=self._get_headers(),
                params={"adminNote": note} if note else {},
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ {data.get('message')}")
            print(f"  Employee: {data.get('employee')}")
            print(f"  Type: {data.get('leaveType')}")
            print(f"  Date: {data.get('leaveDate')}")
            return True

        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False

    def reject_leave(self, leave_id: int, reason: str = None) -> bool:
        """Admin: Reject leave request"""
        url = f"{self.BASE_URL}/leave/reject/{leave_id}"
        
        try:
            print(f"-> Rejecting leave id: {leave_id}")
            response = requests.post(
                url,
                headers=self._get_headers(),
                params={"reason": reason} if reason else {},
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ {data.get('message')}")
            print(f"  Employee: {data.get('employee')}")
            return True

        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
        
    def get_my_leaves(self) -> list:
        """Get all leave requests of the current user (employee/admin)"""
        url = f"{self.BASE_URL}/leave/my-leaves"
        try:
            print(f"-> Fetching my leaves from {url}...")
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            print(f"✓ Found {len(data)} leave requests")
            return data
        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
        
    def get_employee_leaves(self, employee_code: str) -> list:
        """Admin: Get all leaves of employee"""
        url = f"{self.BASE_URL}/leave/employee/{employee_code}"
        
        try:
            print(f"-> Fetching leaves for {employee_code}")
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} leave requests")
            return data

        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None

    def get_leaves_by_date(self, date_str: str) -> list:
        """Admin: Get approved leaves by date"""
        url = f"{self.BASE_URL}/leave/by-date/{date_str}"
        
        try:
            print(f"-> Fetching approved leaves for {date_str}")
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} approved leaves")
            return data

        except requests.exceptions.HTTPError as e:
            try:
                error_msg = e.response.json().get('error', 'Unknown error')
            except:
                error_msg = e.response.text
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    def create_ot_request(self, request_date: str, request_hours: float, reason: str) -> dict:
        """Employee: Tạo yêu cầu OT"""
        url = f"{self.BASE_URL}/user/ot-requests"
        payload = {
            "requestDate": request_date,
            "requestHours": request_hours,
            "reason": reason
        }
        try:
            print(f"-> Creating OT request for {request_date} ({request_hours}h)...")
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            print(f"✓ OT request created: {data.get('otRequestId')}")
            return data
        except Exception as e:
            print(f"✗ Error creating OT request: {e}")
            return None

    def get_my_ot_requests(self) -> list:
        """Employee: Xem lịch sử yêu cầu OT của mình"""
        url = f"{self.BASE_URL}/user/ot-requests"
        try:
            print(f"-> Fetching my OT requests...")
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            print(f"✓ Found {len(data)} OT requests")
            return data
        except Exception as e:
            print(f"✗ Error fetching my OT requests: {e}")
            return []

    def get_all_ot_requests(self, status: str = None) -> list:
        """Admin: Xem tất cả yêu cầu OT (có thể lọc theo trạng thái)"""
        url = f"{self.BASE_URL}/admin/ot-requests"
        params = {"status": status} if status else {}
        try:
            print(f"-> Fetching all OT requests (status={status})...")
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            print(f"✓ Found {len(data)} OT requests")
            return data
        except Exception as e:
            print(f"✗ Error fetching OT requests: {e}")
            return []

    def update_ot_request_status(self, request_id: int, status: str, admin_note: str = None) -> dict:
        """Admin: Duyệt hoặc từ chối yêu cầu OT"""
        url = f"{self.BASE_URL}/admin/ot-requests/{request_id}"
        payload = {"status": status}
        if admin_note:
            payload["adminNote"] = admin_note
        try:
            print(f"-> Updating OT request {request_id} to {status}...")
            response = requests.put(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            print(f"✓ OT request updated: {data.get('status')}")
            return data
        except Exception as e:
            print(f"✗ Error updating OT request: {e}")
            return None

    def get_ot_request_detail(self, request_id: int) -> dict:
        """Admin: Xem chi tiết một yêu cầu OT"""
        url = f"{self.BASE_URL}/admin/ot-requests/{request_id}"
        try:
            print(f"-> Fetching OT request detail for ID {request_id}...")
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            print(f"✓ OT request detail loaded")
            return data
        except Exception as e:
            print(f"✗ Error fetching OT request detail: {e}")
            return None

    def hard_delete_ot_request(self, request_id: int) -> bool:
        """Admin: Xóa vĩnh viễn yêu cầu OT"""
        url = f"{self.BASE_URL}/admin/ot-requests/{request_id}/hard"
        try:
            print(f"-> Hard deleting OT request {request_id}...")
            response = requests.delete(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            print("✓ OT request hard deleted")
            return True
        except Exception as e:
            print(f"✗ Error hard deleting OT request: {e}")
            return False

    def soft_delete_ot_request(self, request_id: int) -> bool:
        """Admin: Ẩn (soft delete) yêu cầu OT"""
        url = f"{self.BASE_URL}/admin/ot-requests/{request_id}"
        try:
            print(f"-> Soft deleting OT request {request_id}...")
            response = requests.delete(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            print("✓ OT request soft deleted")
            return True
        except Exception as e:
            print(f"✗ Error soft deleting OT request: {e}")
            return False
    # ============ UTILITY ============
    def is_authenticated(self) -> bool:
        """Check if authenticated"""
        return self.access_token is not None

# ============ TEST SECTION ============
if __name__ == "__main__":
    # Test connection
    client = APIClient()
    print("Testing API Client...")
    print(f"Base URL: {client.BASE_URL}")
    print(f"Authenticated: {client.is_authenticated()}")
    
    # Test shift time
    try:
        shift_data = client.get_public_shift_time()
        print(f"Shift time test: {shift_data is not None}")
    except Exception as e:
        print(f"Shift time test error: {e}")
# ============ PAYROLL (TÍNH LƯƠNG) ============

def get_my_salary(self, month: int = None, year: int = None) -> dict:
    """Employee/Admin: Xem lương của chính mình"""
    url = f"{self.BASE_URL}/payroll/my-salary"
    
    from datetime import datetime
    if month is None:
        month = datetime.now().month
    if year is None:
        year = datetime.now().year
    
    params = {"month": month, "year": year}
    
    try:
        print(f"-> Fetching my salary for {month}/{year}...")
        response = requests.get(
            url,
            headers=self._get_headers(),
            params=params,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        print(f"✓ Salary retrieved:")
        print(f"  Employee: {data.get('employeeCode')} - {data.get('fullName')}")
        print(f"  Base Salary: {data.get('baseSalary')}")
        print(f"  Total Salary: {data.get('totalSalary')}")
        return data
    except requests.exceptions.HTTPError as e:
        try:
            error_msg = e.response.json().get('error', 'Unknown error')
        except:
            error_msg = e.response.text
        print(f"✗ Error: {error_msg}")
        return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def get_employee_salary(self, employee_code: str, month: int = None, year: int = None) -> dict:
    """Admin: Xem lương của một nhân viên bất kỳ"""
    url = f"{self.BASE_URL}/payroll/{employee_code}"
    
    from datetime import datetime
    if month is None:
        month = datetime.now().month
    if year is None:
        year = datetime.now().year
    
    params = {"month": month, "year": year}
    
    try:
        print(f"-> Fetching salary for {employee_code} ({month}/{year})...")
        response = requests.get(
            url,
            headers=self._get_headers(),
            params=params,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        print(f"✓ Salary retrieved:")
        print(f"  Employee: {data.get('employeeCode')} - {data.get('fullName')}")
        print(f"  Total Salary: {data.get('totalSalary')}")
        return data
    except requests.exceptions.HTTPError as e:
        try:
            error_msg = e.response.json().get('error', 'Unknown error')
        except:
            error_msg = e.response.text
        print(f"✗ Error: {error_msg}")
        return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def get_all_payroll(self, month: int = None, year: int = None, page: int = 0, size: int = 50) -> list:
    """Admin: Xem bảng lương toàn công ty (có phân trang)"""
    url = f"{self.BASE_URL}/payroll/all"
    
    from datetime import datetime
    if month is None:
        month = datetime.now().month
    if year is None:
        year = datetime.now().year
    
    params = {
        "month": month,
        "year": year,
        "page": page,
        "size": size
    }
    
    try:
        print(f"-> Fetching all payroll for {month}/{year} (page {page}, size {size})...")
        response = requests.get(
            url,
            headers=self._get_headers(),
            params=params,
            timeout=15
        )
        response.raise_for_status()
        data = response.json()
        print(f"✓ Found {len(data)} payroll records")
        return data
    except requests.exceptions.HTTPError as e:
        try:
            error_msg = e.response.json().get('error', 'Unknown error')
        except:
            error_msg = e.response.text
        print(f"✗ Error: {error_msg}")
        return []
    except Exception as e:
        print(f"✗ Error: {e}")
        return []

def adjust_payroll(self, employee_code: str, month: int, year: int, 
                   bonus: float = None, deduction: float = None, note: str = None) -> dict:
    """Admin: Điều chỉnh lương (thưởng/phạt)"""
    url = f"{self.BASE_URL}/payroll/adjust"
    
    payload = {
        "employeeCode": employee_code,
        "month": month,
        "year": year
    }
    
    if bonus is not None:
        payload["bonus"] = bonus
    if deduction is not None:
        payload["deduction"] = deduction
    if note is not None:
        payload["note"] = note
    
    try:
        print(f"-> Adjusting payroll for {employee_code} ({month}/{year})...")
        response = requests.post(
            url,
            headers=self._get_headers(),
            json=payload,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        print(f"✓ Payroll adjusted successfully")
        print(f"  New Total Salary: {data.get('totalSalary')}")
        return data
    except requests.exceptions.HTTPError as e:
        try:
            error_msg = e.response.json().get('error', 'Unknown error')
        except:
            error_msg = e.response.text
        print(f"✗ Error: {error_msg}")
        return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def calculate_payroll(self, employee_code: str, month: int = None, year: int = None) -> dict:
    """Admin: Tính lương chi tiết cho một nhân viên"""
    url = f"{self.BASE_URL}/payroll/calculate"
    
    from datetime import datetime
    if month is None:
        month = datetime.now().month
    if year is None:
        year = datetime.now().year
    
    params = {
        "employeeCode": employee_code,
        "month": month,
        "year": year
    }
    
    try:
        print(f"-> Calculating payroll for {employee_code} ({month}/{year})...")
        response = requests.get(
            url,
            headers=self._get_headers(),
            params=params,
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        print(f"✓ Payroll calculated successfully")
        print(f"  Employee: {data.get('employeeCode')} - {data.get('fullName')}")
        print(f"  Total Salary: {data.get('totalSalary')}")
        return data
    except requests.exceptions.HTTPError as e:
        try:
            error_msg = e.response.json().get('error', 'Unknown error')
        except:
            error_msg = e.response.text
        print(f"✗ Error: {error_msg}")
        return None
    except Exception as e:
        print(f"✗ Error: {e}")
        return None

def payroll_health_check(self) -> bool:
    """Kiểm tra Payroll Service có hoạt động không"""
    url = f"{self.BASE_URL}/payroll/health"
    try:
        print("-> Checking payroll service health...")
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        print(f"✓ Payroll service is running: {response.text}")
        return True
    except Exception as e:
        print(f"✗ Payroll service error: {e}")
        return False        