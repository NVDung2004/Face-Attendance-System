import requests
from typing import Optional, Dict, Any, List
from .base_client import BaseAPIClient

class OtAPI(BaseAPIClient):
    """
    OT API - Overtime request management
    
    Endpoints from:
    - UserOtController.java (/api/user/ot-requests)
    - AdminOtController.java (/api/admin/ot-requests)
    """
    
    # ============ EMPLOYEE OT REQUESTS ============
    
    def create_ot_request(self, request_date: str, request_hours: float, reason: str) -> Optional[Dict[str, Any]]:
        """
        Employee: Create OT request
        
        Backend endpoint: POST /api/user/ot-requests
        From: UserOtController.java
        
        Args:
            request_date: Request date in YYYY-MM-DD format
            request_hours: Number of OT hours (e.g., 2.5)
            reason: Reason for OT request
            
        Returns:
            Dictionary containing OT request data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/user/ot-requests"
        
        payload = {
            "requestDate": request_date,
            "requestHours": request_hours,
            "reason": reason
        }
        
        try:
            print(f"-> Creating OT request for {request_date} ({request_hours}h)...")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ OT request created: ID {data.get('otRequestId')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def get_my_ot_requests(self) -> List[Dict[str, Any]]:
        """
        Employee: Get my OT request history
        
        Backend endpoint: GET /api/user/ot-requests
        From: UserOtController.java
        
        Returns:
            List of OT request dictionaries
        """
        url = f"{self.BASE_URL}/user/ot-requests"
        
        try:
            print(f"-> Fetching my OT requests...")
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} OT requests")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return []
        except Exception as e:
            print(f"✗ Error: {e}")
            return []
    
    # ============ ADMIN OT MANAGEMENT ============
    
    def get_all_ot_requests(self, status: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Admin: Get all OT requests (with optional status filter)
        
        Backend endpoint: GET /api/admin/ot-requests
        From: AdminOtController.java
        
        Args:
            status: Filter by status (PENDING, APPROVED, REJECTED) - optional
            
        Returns:
            List of OT request dictionaries
        """
        url = f"{self.BASE_URL}/admin/ot-requests"
        
        params = {}
        if status:
            params["status"] = status
        
        try:
            print(f"-> Fetching all OT requests (status={status if status else 'ALL'})...")
            response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} OT requests")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return []
        except Exception as e:
            print(f"✗ Error: {e}")
            return []
    
    def get_ot_request_detail(self, request_id: int) -> Optional[Dict[str, Any]]:
        """
        Admin: Get OT request detail
        
        Backend endpoint: GET /api/admin/ot-requests/{requestId}
        From: AdminOtController.java
        
        Args:
            request_id: OT request ID
            
        Returns:
            Dictionary containing OT request data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/admin/ot-requests/{request_id}"
        
        try:
            print(f"-> Fetching OT request detail for ID {request_id}...")
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ OT request detail loaded")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def update_ot_request_status(self, request_id: int, status: str, admin_note: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Admin: Approve or reject OT request
        
        Backend endpoint: PUT /api/admin/ot-requests/{requestId}
        From: AdminOtController.java
        
        Args:
            request_id: OT request ID
            status: New status (APPROVED or REJECTED)
            admin_note: Admin note (optional)
            
        Returns:
            Dictionary containing updated OT request data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/admin/ot-requests/{request_id}"
        
        payload = {
            "status": status
        }
        
        if admin_note:
            payload["adminNote"] = admin_note
        
        try:
            print(f"-> Updating OT request {request_id} to {status}...")
            response = requests.put(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ OT request updated: {data.get('status')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def hard_delete_ot_request(self, request_id: int) -> bool:
        """
        Admin: Permanently delete OT request from database
        
        Backend endpoint: DELETE /api/admin/ot-requests/{requestId}/hard
        From: AdminOtController.java
        
        Args:
            request_id: OT request ID
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.BASE_URL}/admin/ot-requests/{request_id}/hard"
        
        try:
            print(f"-> Hard deleting OT request {request_id}...")
            response = requests.delete(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            print(f"✓ OT request permanently deleted")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def soft_delete_ot_request(self, request_id: int) -> bool:
        """
        Admin: Hide OT request (soft delete - can be recovered)
        
        Backend endpoint: DELETE /api/admin/ot-requests/{requestId}
        From: AdminOtController.java
        
        Args:
            request_id: OT request ID
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.BASE_URL}/admin/ot-requests/{request_id}"
        
        try:
            print(f"-> Soft deleting OT request {request_id}...")
            response = requests.delete(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            print(f"✓ OT request hidden (can be recovered)")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False