"""
Employee Overtime API Client
Handles creation and retrieval of OT requests for regular employees.
"""
import requests
import json
from typing import Optional, Dict, Any, List
from .base_client import BaseAPIClient 

class EmployeeOtAPI(BaseAPIClient):
   

    def submit_ot_request(self, date: str, hours: float, reason: str) -> Optional[Dict[str, Any]]:
        url = f"{self.BASE_URL}/user/ot/request"
        
        payload = {
            "date": date,
            "hours": hours,
            "reason": reason
        }

        headers = self._get_headers()
        
        print(f"\n{'='*60}")
        print(f"📤 GỬI YÊU CẦU OT - Employee")
        print(f"Ngày: {date}, Giờ: {hours}h")
        print(f"Lý do: {reason[:40]}...")
        print(f"{'='*60}")

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=10)
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                message = response.text.strip()
                print(f" Yêu cầu OT đã được gửi thành công. Phản hồi: {message}")
                return {"success": True, "message": message}
                
            elif response.status_code == 400:
                print(" LỖI DỮ LIỆU: Yêu cầu bị từ chối.")
                try:
                    error_data = response.json()
                    print(f"   Chi tiết: {error_data.get('message', 'Lỗi không xác định')}")
                    return {"success": False, "error": error_data.get('message')}
                except json.JSONDecodeError:
                    print("   Phản hồi không phải JSON.")
                    return {"success": False, "error": response.text}
            
            else:
                print(f" Lỗi API: {response.status_code}")
                return {"success": False, "error": f"API failed with status code {response.status_code}"}

        except requests.exceptions.RequestException as e:
            print(f" Lỗi kết nối API OT: {e}")
            return {"success": False, "error": str(e)}

    def get_my_ot_requests(self) -> List[Dict[str, Any]]:
        url = f"{self.BASE_URL}/user/ot/my-requests"

        try:
            print(f"-> Đang lấy lịch sử yêu cầu OT...")
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f" Đã tìm thấy {len(data)} yêu cầu OT.")
            return data

        except requests.exceptions.RequestException as e:
            print(f" Lỗi lấy lịch sử OT: {e}")
            return []
    def cancel_ot_request(self, request_id: int) -> Optional[Dict[str, Any]]:
        url = f"{self.BASE_URL}/user/ot/cancel/{request_id}"
        headers = self._get_headers()
        
        print(f"\n{'='*60}")
        print(f" GỬI YÊU CẦU HỦY OT - Employee (ID: {request_id})")
        print(f"{'='*60}")
        
        try:
            # Sử dụng requests.delete
            response = requests.delete(url, headers=headers, timeout=10)
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                # Phản hồi thành công được mong đợi là JSON
                try:
                    message = response.json().get("message", "Yêu cầu hủy thành công.")
                except json.JSONDecodeError:
                    message = response.text.strip()
                    
                print(f" {message}")
                return {"success": True, "message": message}
            
            elif response.status_code in [400, 404]:
                print(" LỖI HỦY: Yêu cầu không hợp lệ hoặc không tìm thấy.")
                
                #  FIX: Xử lý an toàn khi Server trả về Text thay vì JSON (Lỗi Expecting value)
                try:
                    # Cố gắng đọc JSON để lấy chi tiết lỗi
                    error_data = response.json()
                    error_msg = error_data.get('message', 'Lỗi không xác định từ JSON.')
                except json.JSONDecodeError:
                    # Nếu không phải JSON, lấy phản hồi dạng Text
                    error_msg = response.text.strip() 
                    print("   Phản hồi không phải JSON (Backend Error).")
                
                print(f"   Chi tiết: {error_msg}")
                return {"success": False, "error": error_msg}
                
            else:
                print(f" Lỗi API: {response.status_code}")
                return {"success": False, "error": f"API failed with status code {response.status_code}"}

        except requests.exceptions.RequestException as e:
            # Lỗi kết nối
            print(f" Lỗi kết nối API Hủy OT: {e}")
            return {"success": False, "error": str(e)}