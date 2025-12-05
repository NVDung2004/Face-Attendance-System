# """OT API - Overtime request management"""

# import requests
# from typing import Optional, Dict, Any, List
# from datetime import datetime
# from .base_client import BaseAPIClient


# class OtAPI(BaseAPIClient):
#     """
#     OT API - Overtime request management
    
#     Endpoints from:
#     - UserOtController.java (/api/user/ot-requests/*)
#     - AdminOtController.java (/api/admin/ot-requests/*)
#     """
    
#     # ============ EMPLOYEE OT REQUESTS ============
    
#     def create_ot_request(
#         self,
#         request_date: str,
#         request_hours: float,
#         reason: str,
#         ot_type: str = "NORMAL"  # ← DEFAULT VALUE
#     ) -> Optional[Dict[str, Any]]:
#         """
#         Employee: Create OT request
        
#         Backend endpoint: POST /api/user/ot-requests
#         From: UserOtController.java
        
#         Args:
#             request_date: Request date (ISO format: YYYY-MM-DDTHH:MM:SS)
#             request_hours: Number of hours
#             reason: Reason for OT
#             ot_type: OT type ("NORMAL" or "WEEKEND")
            
#         Returns:
#             Dictionary containing created OT request if successful, None otherwise
#         """
#         url = f"{self.BASE_URL}/user/ot-requests"
        
#         payload = {
#             "requestDate": request_date,
#             "requestHours": request_hours,
#             "reason": reason,
#             "type": ot_type  # ← ĐÚNG FIELD NAME
#         }
        
#         try:
#             print(f"-> Creating OT request for {request_date[:10]} ({request_hours}h, {ot_type})...")
#             print(f"   Payload: {payload}")
            
#             response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ OT request created successfully")
#             print(f"  ID: {data.get('otRequestId')}")
#             print(f"  Status: {data.get('status')}")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return None
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             import traceback
#             traceback.print_exc()
#             return None
    
#     def get_my_ot_requests(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
#         """
#         Employee: Get my OT requests
        
#         Backend endpoint: GET /api/user/ot-requests
#         From: UserOtController.java
        
#         Args:
#             status: Filter by status ("PENDING", "APPROVED", "REJECTED") - optional
            
#         Returns:
#             List of OT request dictionaries
#         """
#         url = f"{self.BASE_URL}/user/ot-requests"
        
#         params = {}
#         if status:
#             params["status"] = status
        
#         try:
#             print(f"-> Fetching my OT requests{f' (status: {status})' if status else ''}...")
#             response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ Found {len(data)} OT request(s)")
            
#             # Show first 3
#             for ot in data[:3]:
#                 print(f"  • {ot.get('requestDate', 'N/A')[:10]} - {ot.get('requestHours')}h - {ot.get('status')}")
            
#             if len(data) > 3:
#                 print(f"  ... and {len(data) - 3} more")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return []
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return []
    
#     # ============ ADMIN OT MANAGEMENT ============
    
#     def get_all_ot_requests(self, status: Optional[str] = None, page: int = 0, size: int = 50) -> List[Dict[str, Any]]:
#         """
#         Admin: Get all OT requests (with pagination)
        
#         Backend endpoint: GET /api/admin/ot-requests
#         From: AdminOtController.java
        
#         Args:
#             status: Filter by status ("PENDING", "APPROVED", "REJECTED") - optional
#             page: Page number (default: 0)
#             size: Page size (default: 50)
            
#         Returns:
#             List of OT request dictionaries
#         """
#         url = f"{self.BASE_URL}/admin/ot-requests"
        
#         params = {
#             "page": page,
#             "size": size
#         }
#         if status:
#             params["status"] = status
        
#         try:
#             print(f"-> Fetching all OT requests{f' (status: {status})' if status else ''}...")
#             response = requests.get(url, headers=self._get_headers(), params=params, timeout=15)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ Found {len(data)} OT request(s)")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return []
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return []
    
#     def get_ot_request_detail(self, ot_request_id: int) -> Optional[Dict[str, Any]]:
#         """
#         Admin: Get OT request detail
        
#         Backend endpoint: GET /api/admin/ot-requests/{id}
#         From: AdminOtController.java
        
#         Args:
#             ot_request_id: OT request ID
            
#         Returns:
#             Dictionary containing OT request detail if successful, None otherwise
#         """
#         url = f"{self.BASE_URL}/admin/ot-requests/{ot_request_id}"
        
#         try:
#             print(f"-> Fetching OT request #{ot_request_id}...")
#             response = requests.get(url, headers=self._get_headers(), timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ OT request detail retrieved")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return None
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return None
    
#     def update_ot_request_status(self, ot_request_id: int, status: str, admin_note: Optional[str] = None) -> Optional[Dict[str, Any]]:
#         """
#         Admin: Approve or reject OT request
        
#         Backend endpoint: PUT /api/admin/ot-requests/{id}  ← FIX URL
#         From: AdminOtController.java
        
#         Args:
#             ot_request_id: OT request ID
#             status: New status ("APPROVED" or "REJECTED")
#             admin_note: Admin note (optional)
            
#         Returns:
#             Dictionary containing updated OT request if successful, None otherwise
#         """
#         # ✅ FIX: Bỏ /status ở cuối
#         url = f"{self.BASE_URL}/admin/ot-requests/{ot_request_id}"
        
#         payload = {
#             "status": status
#         }
#         if admin_note:
#             payload["adminNote"] = admin_note
        
#         try:
#             print(f"-> Updating OT request #{ot_request_id} to {status}...")
#             print(f"   Payload: {payload}")
#             print(f"   URL: {url}")
            
#             response = requests.put(url, headers=self._get_headers(), json=payload, timeout=10)
            
#             print(f"   Response status: {response.status_code}")
#             print(f"   Response body: {response.text[:500]}")
            
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ OT request status updated to {status}")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             print(f"❌ HTTP Error {e.response.status_code}:")
#             print(f"   Response: {e.response.text}")
            
#             try:
#                 error_data = e.response.json()
#                 error_msg = error_data.get('message') or error_data.get('error') or str(error_data)
#             except:
#                 error_msg = e.response.text or str(e)
            
#             print(f"✗ Error: {error_msg}")
#             return None
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             import traceback
#             traceback.print_exc()
#             return None
        
#     def hard_delete_ot_request(self, ot_request_id: int) -> bool:
#         """
#         Admin: Permanently delete OT request
        
#         Backend endpoint: DELETE /api/admin/ot-requests/{id}/hard
#         From: AdminOtController.java
        
#         Args:
#             ot_request_id: OT request ID
            
#         Returns:
#             True if deleted successfully, False otherwise
#         """
#         url = f"{self.BASE_URL}/admin/ot-requests/{ot_request_id}/hard"
        
#         try:
#             print(f"-> Hard deleting OT request #{ot_request_id}...")
#             response = requests.delete(url, headers=self._get_headers(), timeout=10)
#             response.raise_for_status()
            
#             print(f"✓ OT request #{ot_request_id} deleted permanently")
#             return True
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return False
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return False
    
#     def soft_delete_ot_request(self, ot_request_id: int) -> bool:
#         """
#         Admin: Soft delete OT request (mark as deleted)
        
#         Backend endpoint: DELETE /api/admin/ot-requests/{id}/soft
#         From: AdminOtController.java
        
#         Args:
#             ot_request_id: OT request ID
            
#         Returns:
#             True if deleted successfully, False otherwise
#         """
#         url = f"{self.BASE_URL}/admin/ot-requests/{ot_request_id}/soft"
        
#         try:
#             print(f"-> Soft deleting OT request #{ot_request_id}...")
#             response = requests.delete(url, headers=self._get_headers(), timeout=10)
#             response.raise_for_status()
            
#             print(f"✓ OT request #{ot_request_id} marked as deleted")
#             return True
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return False
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return False