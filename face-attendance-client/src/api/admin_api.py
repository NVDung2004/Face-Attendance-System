import requests
from typing import Dict, Any, Optional
from .base_client import BaseAPIClient

class AdminAPI(BaseAPIClient):
    """
    Admin API - Admin-specific operations
    
    Endpoints from:
    - AdminController.java (/api/admin/auth/register)
    
    Note: Most admin operations are in auth_api.py (login/logout/refresh)
    """
    
    # ============ USER REGISTRATION ============
    
    def admin_register_user(self, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Admin: Register new user/employee via /api/admin/auth/register
        
        Args:
            user_data: Dictionary containing user information
            
        Returns:
            Dictionary containing created user data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/admin/auth/register"
        
        try:
            print(f"-> Creating user: {user_data.get('fullName')}...")
            print(f"📤 API URL: {url}")
            print(f"📤 Payload: {user_data}")
            
            response = requests.post(url, headers=self._get_headers(), json=user_data, timeout=10)
            
            print(f"📥 Response Status: {response.status_code}")
            print(f"📥 Response Text: {response.text[:200]}")
            
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ User created successfully")
            print(f"  Employee Code: {data.get('employeeCode')}")
            print(f"  Full Name: {data.get('fullName')}")
            print(f"  Department: {data.get('department')}")
            print(f"  Position: {data.get('position')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f"❌ HTTP Error: {e.response.status_code}")
            try:
                error_data = e.response.json()
                print(f"❌ Error Detail: {error_data}")
            except:
                print(f"❌ Error Text: {e.response.text}")
            return None
        except Exception as e:
            print(f"❌ Exception: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return None
    def get_all_departments(self) -> list:
        """Admin: Get all departments"""
        url = f"{self.BASE_URL}/departments"
        try:
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            return response.json()
        except:
            return []

    def get_all_positions(self) -> list:
        """Admin: Get all positions"""
        url = f"{self.BASE_URL}/admin/positions"
        try:
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            return response.json()
        except:
            return []    