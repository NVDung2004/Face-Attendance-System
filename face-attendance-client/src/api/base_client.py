import requests
from typing import Optional, Dict, Any

class BaseAPIClient:
    """Base API Client - Foundation for all API modules"""
    
    def __init__(self, base_url: str = "http://localhost:8080/api"):
        """
        Initialize Base API Client
        
        Args:
            base_url: Backend API base URL (default: http://localhost:8080/api)
        """
        self.BASE_URL = base_url
        
        # Authentication tokens
        self.access_token: Optional[str] = None
        self.refresh_token: Optional[str] = None
        
        # User information
        self.user_role: Optional[str] = None
        self.employee_code: Optional[str] = None
        self.full_name: Optional[str] = None
        self.position: Optional[str] = None
        self.department: Optional[str] = None
        self.user_id: Optional[int] = None
    
    def _get_headers(self) -> Dict[str, str]:
        """
        Create headers for protected requests (with Access Token)
        
        Returns:
            Dictionary containing Content-Type and Authorization headers
        """
        headers = {'Content-Type': 'application/json'}
        if self.access_token:
            headers['Authorization'] = f'Bearer {self.access_token}'
        return headers
    
    def _handle_error(self, e: Exception) -> str:
        """
        Handle and format error messages from API responses
        
        Args:
            e: Exception object from request
            
        Returns:
            Formatted error message string
        """
        try:
            if hasattr(e, 'response') and e.response is not None:
                # Try to parse JSON error
                error_data = e.response.json()
                return error_data.get('error', error_data.get('message', 'Unknown error'))
        except:
            pass
        
        # Fallback to response text or exception string
        if hasattr(e, 'response') and e.response is not None:
            return e.response.text
        return str(e)
    
    def is_authenticated(self) -> bool:
        """
        Check if user is authenticated (has valid access token)
        
        Returns:
            True if authenticated, False otherwise
        """
        return self.access_token is not None
    
    def is_admin(self) -> bool:
        """
        Check if current user has ADMIN role
        
        Returns:
            True if user is admin, False otherwise
        """
        return self.user_role == "ADMIN"
    
    def is_employee(self) -> bool:
        """
        Check if current user has EMPLOYEE role
        
        Returns:
            True if user is employee, False otherwise
        """
        return self.user_role == "EMPLOYEE"
    
    def clear_auth(self) -> None:
        """Clear all authentication data and user information"""
        self.access_token = None
        self.refresh_token = None
        self.user_role = None
        self.employee_code = None
        self.full_name = None
        self.position = None
        self.department = None
        self.user_id = None
    
    def get_user_info(self) -> Dict[str, Any]:
        """
        Get current user information as dictionary
        
        Returns:
            Dictionary containing user information
        """
        return {
            "employee_code": self.employee_code,
            "full_name": self.full_name,
            "position": self.position,
            "department": self.department,
            "role": self.user_role,
            "user_id": self.user_id,
            "is_authenticated": self.is_authenticated()
        }