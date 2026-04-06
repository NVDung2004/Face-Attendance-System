import requests
from .base_client import BaseAPIClient
from typing import Optional, Dict, Any

class AdminAttendanceAPI(BaseAPIClient):
        def get_attendance_detail_by_day(self, date_str: str) -> list:
            """Lấy chi tiết chấm công từng nhân viên theo ngày"""
            url = f"{self.BASE_URL}/admin/summary/day/detail?date={date_str}"
            try:
                print(f"-> Lấy chi tiết chấm công ngày {date_str}...")
                response = requests.get(url, headers=self._get_headers(), timeout=10)
                response.raise_for_status()
                data = response.json()
                print(f" Chi tiết ngày: {len(data)} bản ghi")
                return data
            except Exception as e:
                print(f" Lỗi lấy chi tiết ngày: {e}")
                return []

        def get_attendance_detail_by_month(self, year: int, month: int) -> list:
            """Lấy chi tiết chấm công từng nhân viên theo tháng"""
            url = f"{self.BASE_URL}/admin/summary/month/detail?year={year}&month={month}"
            try:
                print(f"-> Lấy chi tiết chấm công tháng {month}/{year}...")
                response = requests.get(url, headers=self._get_headers(), timeout=10)
                response.raise_for_status()
                data = response.json()
                print(f" Chi tiết tháng: {len(data)} bản ghi")
                return data
            except Exception as e:
                print(f" Lỗi lấy chi tiết tháng: {e}")
                return []
        def get_attendance_summary_by_day(self, date_str: str) -> dict:
            """Lấy thống kê chấm công đúng giờ/trễ theo ngày cho admin"""
            url = f"{self.BASE_URL}/admin/summary/day?date={date_str}"
            try:
                print(f"-> Lấy thống kê chấm công ngày {date_str}...")
                response = requests.get(url, headers=self._get_headers(), timeout=10)
                response.raise_for_status()
                data = response.json()
                print(f" Thống kê ngày: {data}")
                return data
            except Exception as e:
                print(f" Lỗi lấy thống kê ngày: {e}")
                return {}

        def get_attendance_summary_by_month(self, year: int, month: int) -> dict:
            """Lấy thống kê chấm công đúng giờ/trễ theo tháng cho admin"""
            url = f"{self.BASE_URL}/admin/summary/month?year={year}&month={month}"
            try:
                print(f"-> Lấy thống kê chấm công tháng {month}/{year}...")
                response = requests.get(url, headers=self._get_headers(), timeout=10)
                response.raise_for_status()
                data = response.json()
                print(f" Thống kê tháng: {data}")
                return data
            except Exception as e:
                print(f" Lỗi lấy thống kê tháng: {e}")
                return {}
 

        def manual_override(self, employee_code, date, check_in_time=None, check_out_time=None, status=None, reason=None):
            url = f"{self.BASE_URL}/admin/override"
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
                    print(f" Attendance overridden successfully")
                    return True
                else:
                    print(f" Override failed: {response.status_code}")
                    print(f"   Response: {response.text}")
                    return False
            except Exception as e:
                print(f" Manual override error: {e}")
                return False

        def delete_attendance_log(self, employee_code, date):
            url = f"{self.BASE_URL}/admin/delete-log"
            
            # Dữ liệu cần gửi
            payload = {
                'employeeCode': employee_code,
                'date': date
            }
            
            try:
                print(f"-> Deleting attendance log for {employee_code} on {date}...")
                
                response = requests.delete(
                    url,
                    headers=self._get_headers(),
                    json=payload, 
                    timeout=10
                )
                
                if response.status_code in [200, 204]:
                    print(f" Attendance log deleted successfully")
                    return True
                else:
                    print(f" Delete failed: {response.status_code}")
                    print(f"   Response: {response.text}")
                    return False
            except Exception as e:
                print(f" Delete attendance log error: {e}")
                return False

        def reset_all_today(self):
            url = f"{self.BASE_URL}/admin/reset"
            
            try:
                print(f"-> Resetting all attendance logs for today...")
                response = requests.post(
                    url,
                    headers=self._get_headers(),
                    timeout=15
                )
                
                if response.status_code == 200:
                    data = response.json()
                    print(f" Reset successful: {data.get('message')}")
                    return True
                else:
                    print(f" Reset failed: {response.status_code}")
                    print(f"   Response: {response.text}")
                    return False
                    
            except Exception as e:
                print(f" Reset error: {e}")
                return False
                
        def get_pending_ot(self, date: str = None) -> list:
            """
            Lấy danh sách các đơn OtRequest (Đã đổi log để phù hợp với UI Re-review)
            LƯU Ý: Chức năng Re-review chỉ hoạt động nếu API Backend trả về cả APPROVED/REJECTED.
            """
            url = f"{self.BASE_URL}/admin/pending-ot"
            
            params = {}
            if date:
                params['date'] = date
            
            try:
                print(f"-> Getting OT requests (date={date or 'all dates'})...")
                response = requests.get(
                    url, 
                    headers=self._get_headers(),
                    params=params,
                    timeout=10
                )
                response.raise_for_status()
                data = response.json()
                
                print(f" Found {len(data)} OT requests")
                
                for request in data:
                    print(f"  - ID {request.get('id')}: {request.get('employeeCode')} | {request.get('requestDate')} | Status: {request.get('status')} | OT: {request.get('hoursRequested')} hours")
                
                return data
                
            except Exception as e:
                # Giả định _handle_error có sẵn trong base_client
                error_msg = self._handle_error(e) if hasattr(self, '_handle_error') else str(e)
                print(f" Error getting OT requests: {error_msg}")
                return []
        

        def review_ot(self, request_id: int, status: str, note: str = None) -> bool:
            """
            Gửi yêu cầu PUT để duyệt (APPROVED) hoặc từ chối (REJECTED) một ĐƠN OT.
            """
            #  FIX: Kiểm tra request_id trước khi gửi để tránh lỗi None
            if request_id is None:
                print(" Error reviewing OT Request: request_id cannot be None.")
                return False

            url = f"{self.BASE_URL}/admin/review-ot/{request_id}" 
            
            payload = {
                "status": status.upper(),
                "note": note or ""
            }
            
            try:
                print(f"-> Gửi PUT Review OT Request (ID={request_id}, status={status})...")
                
                response = requests.put(
                    url,
                    headers=self._get_headers(),
                    json=payload,
                    timeout=10
                )
                response.raise_for_status()
                
                data = response.json()
                print(f" OT Request reviewed successfully: {data.get('message')}")
                return True
                
            except requests.exceptions.HTTPError as e:
                # Giả định _handle_error có sẵn trong base_client
                error_msg = self._handle_error(e) if hasattr(self, '_handle_error') else e.response.text
                print(f" Error reviewing OT Request: {error_msg}")
                return False
            except Exception as e:
                print(f" Lỗi hệ thống khi review OT Request: {e}")
                import traceback
                traceback.print_exc()
                return False