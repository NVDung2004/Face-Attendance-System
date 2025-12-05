# import requests
# from typing import Optional, Dict, Any, List
# from .base_client import BaseAPIClient

# class LeaveAPI(BaseAPIClient):
#     """
#     Leave API - Leave request management
    
#     Endpoints from:
#     - LeaveRequestController.java (/api/leave/*)
#     """
    
#     # ============ EMPLOYEE LEAVE REQUESTS ============
    
#     def request_leave(self, leave_date: str, leave_type: str, reason: Optional[str] = None) -> Optional[Dict[str, Any]]:
#         """
#         Employee: Request leave
        
#         Backend endpoint: POST /api/leave/request
#         From: LeaveRequestController.java
        
#         Args:
#             leave_date: Leave date in YYYY-MM-DD format
#             leave_type: Leave type (FULL_DAY, HALF_DAY, LATE_ARRIVAL, etc.)
#             reason: Reason for leave (optional)
            
#         Returns:
#             Dictionary containing leave request data if successful, None otherwise
#         """
#         url = f"{self.BASE_URL}/leave/request"
        
#         payload = {
#             "leaveDate": leave_date,
#             "leaveType": leave_type,
#             "reason": reason
#         }
        
#         try:
#             print(f"-> Requesting leave: {leave_type} on {leave_date}")
#             response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ Leave request submitted")
#             print(f"  Status: {data.get('status')}")
#             print(f"  Type: {data.get('leaveType')}")
#             print(f"  Date: {data.get('leaveDate')}")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return None
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return None
    
#     def get_my_leaves(self) -> List[Dict[str, Any]]:
#         """
#         Employee/Admin: Get all leave requests of the current user
        
#         Backend endpoint: GET /api/leave/my-leaves
#         From: LeaveRequestController.java
        
#         Returns:
#             List of leave request dictionaries
#         """
#         url = f"{self.BASE_URL}/leave/my-leaves"
        
#         try:
#             print(f"-> Fetching my leaves...")
#             response = requests.get(url, headers=self._get_headers(), timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ Found {len(data)} leave requests")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return []
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return []
    
#     # ============ ADMIN LEAVE MANAGEMENT ============
    
#     def get_pending_leaves(self) -> List[Dict[str, Any]]:
#         """
#         Admin: Get all pending leave requests
        
#         Backend endpoint: GET /api/leave/pending
#         From: LeaveRequestController.java
        
#         Returns:
#             List of pending leave request dictionaries
#         """
#         url = f"{self.BASE_URL}/leave/pending"
        
#         try:
#             print(f"-> Fetching pending leave requests...")
#             response = requests.get(url, headers=self._get_headers(), timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ Found {len(data)} pending requests")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return []
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return []
    
#     def approve_leave(self, leave_id: int, admin_note: Optional[str] = None) -> bool:
#         """
#         Admin: Approve leave request
        
#         Backend endpoint: POST /api/leave/approve/{id}
#         From: LeaveRequestController.java
        
#         Args:
#             leave_id: Leave request ID
#             admin_note: Admin note (optional)
            
#         Returns:
#             True if successful, False otherwise
#         """
#         url = f"{self.BASE_URL}/leave/approve/{leave_id}"
        
#         params = {}
#         if admin_note:
#             params["adminNote"] = admin_note
        
#         try:
#             print(f"-> Approving leave request ID: {leave_id}")
#             response = requests.post(url, headers=self._get_headers(), params=params, timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ {data.get('message', 'Leave approved')}")
#             print(f"  Employee: {data.get('employee')}")
#             print(f"  Type: {data.get('leaveType')}")
#             print(f"  Date: {data.get('leaveDate')}")
            
#             return True
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return False
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return False
    
#     def reject_leave(self, leave_id: int, reason: Optional[str] = None) -> bool:
#         """
#         Admin: Reject leave request
        
#         Backend endpoint: POST /api/leave/reject/{id}
#         From: LeaveRequestController.java
        
#         Args:
#             leave_id: Leave request ID
#             reason: Rejection reason (optional)
            
#         Returns:
#             True if successful, False otherwise
#         """
#         url = f"{self.BASE_URL}/leave/reject/{leave_id}"
        
#         params = {}
#         if reason:
#             params["reason"] = reason
        
#         try:
#             print(f"-> Rejecting leave request ID: {leave_id}")
#             response = requests.post(url, headers=self._get_headers(), params=params, timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ {data.get('message', 'Leave rejected')}")
#             print(f"  Employee: {data.get('employee')}")
            
#             return True
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return False
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return False
    
#     def get_employee_leaves(self, employee_code: str) -> List[Dict[str, Any]]:
#         """
#         Admin: Get all leave requests of a specific employee
        
#         Backend endpoint: GET /api/leave/employee/{employeeCode}
#         From: LeaveRequestController.java
        
#         Args:
#             employee_code: Employee code
            
#         Returns:
#             List of leave request dictionaries
#         """
#         url = f"{self.BASE_URL}/leave/employee/{employee_code}"
        
#         try:
#             print(f"-> Fetching leaves for {employee_code}")
#             response = requests.get(url, headers=self._get_headers(), timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ Found {len(data)} leave requests")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return []
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return []
    
#     def get_leaves_by_date(self, date: str) -> List[Dict[str, Any]]:
#         """
#         Admin: Get all approved leave requests for a specific date
        
#         Backend endpoint: GET /api/leave/by-date/{date}
#         From: LeaveRequestController.java
        
#         Args:
#             date: Date in YYYY-MM-DD format
            
#         Returns:
#             List of approved leave request dictionaries
#         """
#         url = f"{self.BASE_URL}/leave/by-date/{date}"
        
#         try:
#             print(f"-> Fetching approved leaves for {date}")
#             response = requests.get(url, headers=self._get_headers(), timeout=10)
#             response.raise_for_status()
            
#             data = response.json()
#             print(f"✓ Found {len(data)} approved leaves")
            
#             return data
            
#         except requests.exceptions.HTTPError as e:
#             error_msg = self._handle_error(e)
#             print(f"✗ Error: {error_msg}")
#             return []
#         except Exception as e:
#             print(f"✗ Error: {e}")
#             return []