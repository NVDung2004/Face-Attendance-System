import requests
from typing import Optional
from .base_client import BaseAPIClient

class UserAPI(BaseAPIClient):  # ← PHẢI CÓ DÒNG NÀY
    """
    User API - Employee-specific operations
    
    Endpoints from:
    - UserController.java (/api/user/auth/*)
    """
    
    # ============ PASSWORD MANAGEMENT ============
    
    def employee_change_password(self, employee_code: str, old_password: str, new_password: str) -> bool:
        """
        Employee: Change own password via /api/user/auth/change-password
        
        Backend endpoint: POST /api/user/auth/change-password
        From: UserController.java
        
        Args:
            employee_code: Employee code
            old_password: Current password
            new_password: New password
            
        Returns:
            True if password changed successfully, False otherwise
        """
        url = f"{self.BASE_URL}/user/auth/change-password"
        payload = {
            "employeeCode": employee_code,
            "oldPassword": old_password,
            "newPassword": new_password
        }
        
        try:
            print(f"-> Changing password for {employee_code}...")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Password changed successfully")
            print(f"  Message: {data.get('message', 'Password updated')}")
            
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Password change failed: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error changing password: {e}")
            return False