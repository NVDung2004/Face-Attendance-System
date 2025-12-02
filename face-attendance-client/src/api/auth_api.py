import requests
from typing import Optional
from .base_client import BaseAPIClient

class AuthAPI(BaseAPIClient):
    """
    Authentication API - Handles login/logout/refresh token for both Admin and Employee
    
    Endpoints from:
    - AdminController.java (/api/admin/auth/*)
    - UserController.java (/api/user/auth/*)
    """
    
    # ============ ADMIN AUTHENTICATION ============
    
    def login_admin(self, login_id: str, password: str) -> bool:
        """
        Admin login via /api/admin/auth/login
        
        Args:
            login_id: Admin login ID (email or employee code)
            password: Admin password
            
        Returns:
            True if login successful, False otherwise
        """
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
            
            # Store authentication data
            self.access_token = data.get('token')
            self.refresh_token = data.get('refreshToken')
            self.user_role = data.get('role', 'ADMIN')
            self.employee_code = data.get('employeeCode')
            self.full_name = data.get('fullName')
            self.department = data.get('department', 'Administration')
            self.position = data.get('position', 'Administrator')
            
            print(f"✓ Admin login successful")
            print(f"  Token: {self.access_token[:30]}..." if self.access_token else "  Token: None")
            print(f"  Role: {self.user_role}")
            print(f"  Name: {self.full_name}")
            
            return True
            
        except requests.exceptions.Timeout:
            print("✗ Login timeout: Server not responding")
            return False
        except requests.exceptions.ConnectionError:
            print(f"✗ Connection error: Cannot reach server at {self.BASE_URL}")
            return False
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Admin login failed (HTTP {e.response.status_code}): {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Unexpected error during admin login: {e}")
            return False
    
    def admin_logout(self, refresh_token: Optional[str] = None) -> bool:
        """
        Admin logout via /api/admin/auth/logout
        
        Args:
            refresh_token: Refresh token to invalidate (optional, uses stored token if not provided)
            
        Returns:
            True if logout successful, False otherwise
        """
        url = f"{self.BASE_URL}/admin/auth/logout"
        token = refresh_token or self.refresh_token
        
        if not token:
            print("✗ No refresh token available for logout")
            self.clear_auth()
            return False
        
        payload = {"refreshToken": token}
        
        try:
            print(f"-> Calling ADMIN LOGOUT API")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            self.clear_auth()
            print(f"✓ Admin logout successful")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Admin logout failed: {error_msg}")
            self.clear_auth()  # Clear locally even if server logout fails
            return False
        except Exception as e:
            print(f"✗ Error during admin logout: {e}")
            self.clear_auth()
            return False
    
    def admin_refresh_token(self, refresh_token: Optional[str] = None) -> bool:
        """
        Refresh admin access token via /api/admin/auth/refresh-token
        
        Args:
            refresh_token: Refresh token (optional, uses stored token if not provided)
            
        Returns:
            True if refresh successful, False otherwise
        """
        url = f"{self.BASE_URL}/admin/auth/refresh-token"
        token = refresh_token or self.refresh_token
        
        if not token:
            print("✗ No refresh token available")
            return False
        
        payload = {"refreshToken": token}
        
        try:
            print(f"-> Refreshing admin access token")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            self.access_token = data.get('token')
            self.refresh_token = data.get('refreshToken')
            
            print(f"✓ Admin token refreshed successfully")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Token refresh failed: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error during token refresh: {e}")
            return False
    
    # ============ EMPLOYEE AUTHENTICATION ============
    
    def login_employee(self, login_id: str, password: str) -> bool:
        """
        Employee login via /api/user/auth/login
        
        Args:
            login_id: Employee login ID (email or employee code)
            password: Employee password
            
        Returns:
            True if login successful, False otherwise
        """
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
            
            # Store authentication data
            self.access_token = data.get('token')
            self.refresh_token = data.get('refreshToken')
            self.user_role = data.get('role', 'EMPLOYEE')
            self.employee_code = data.get('employeeCode')
            self.full_name = data.get('fullName')
            self.department = data.get('department', 'Unknown Department')
            self.position = data.get('position', 'Employee')
            
            print(f"✓ Employee login successful")
            print(f"  Employee: {self.employee_code} - {self.full_name}")
            print(f"  Department: {self.department}")
            print(f"  Position: {self.position}")
            
            return True
            
        except requests.exceptions.Timeout:
            print("✗ Login timeout: Server not responding")
            return False
        except requests.exceptions.ConnectionError:
            print(f"✗ Connection error: Cannot reach server at {self.BASE_URL}")
            return False
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Employee login failed (HTTP {e.response.status_code}): {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Unexpected error during employee login: {e}")
            return False
    
    def employee_logout(self, refresh_token: Optional[str] = None) -> bool:
        """
        Employee logout via /api/user/auth/logout
        
        Args:
            refresh_token: Refresh token to invalidate (optional, uses stored token if not provided)
            
        Returns:
            True if logout successful, False otherwise
        """
        url = f"{self.BASE_URL}/user/auth/logout"
        token = refresh_token or self.refresh_token
        
        if not token:
            print("✗ No refresh token available for logout")
            self.clear_auth()
            return False
        
        payload = {"refreshToken": token}
        
        try:
            print(f"-> Calling EMPLOYEE LOGOUT API")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            self.clear_auth()
            print(f"✓ Employee logout successful")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Employee logout failed: {error_msg}")
            self.clear_auth()
            return False
        except Exception as e:
            print(f"✗ Error during employee logout: {e}")
            self.clear_auth()
            return False
    
    def employee_refresh_token(self, refresh_token: Optional[str] = None) -> bool:
        """
        Refresh employee access token via /api/user/auth/refresh-token
        
        Args:
            refresh_token: Refresh token (optional, uses stored token if not provided)
            
        Returns:
            True if refresh successful, False otherwise
        """
        url = f"{self.BASE_URL}/user/auth/refresh-token"
        token = refresh_token or self.refresh_token
        
        if not token:
            print("✗ No refresh token available")
            return False
        
        payload = {"refreshToken": token}
        
        try:
            print(f"-> Refreshing employee access token")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            self.access_token = data.get('token')
            self.refresh_token = data.get('refreshToken')
            
            print(f"✓ Employee token refreshed successfully")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Token refresh failed: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error during token refresh: {e}")
            return False
    
    # ============ GENERIC AUTHENTICATION ============
    
    def login(self, login_id: str, password: str) -> bool:
        """
        Generic login - tries admin login first, then employee login
        
        Args:
            login_id: User login ID (email or employee code)
            password: User password
            
        Returns:
            True if login successful, False otherwise
        """
        print(f"-> Attempting generic login for: {login_id}")
        
        # Try admin login first
        if self.login_admin(login_id, password):
            return True
        
        # If admin login fails, try employee login
        print("-> Admin login failed, trying employee login...")
        return self.login_employee(login_id, password)
    
    def logout(self) -> bool:
        """
        Generic logout - calls appropriate logout based on user role
        
        Returns:
            True if logout successful, False otherwise
        """
        if not self.is_authenticated():
            print("✗ Not authenticated")
            return False
        
        if self.is_admin():
            return self.admin_logout()
        elif self.is_employee():
            return self.employee_logout()
        else:
            print("✗ Unknown user role")
            self.clear_auth()
            return False