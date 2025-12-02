from .base_client import BaseAPIClient
from .auth_api import AuthAPI
from .admin_api import AdminAPI
from .user_api import UserAPI
from .attendance_api import AttendanceAPI
from .shift_api import ShiftAPI
from .leave_api import LeaveAPI
from .ot_api import OtAPI
from .payroll_api import PayrollAPI
from .department_api import DepartmentAPI
from .position_api import PositionAPI

class APIClient(
    AuthAPI,
    AdminAPI,
    UserAPI,
    AttendanceAPI,
    ShiftAPI,
    LeaveAPI,
    OtAPI,
    PayrollAPI,
    DepartmentAPI,
    PositionAPI
):
    """
    Unified API Client - Combines all API modules
    
    Inherits from:
    - AuthAPI: Login/logout/refresh token (admin + employee)
    - AdminAPI: Admin operations (register user)
    - UserAPI: Employee operations (change password)
    - AttendanceAPI: Attendance operations (process, register face, override, reset)
    - ShiftAPI: Shift time operations (get/set shift time)
    - LeaveAPI: Leave request operations (request, approve, reject)
    - OtAPI: OT request operations (create, approve, reject, delete)
    - PayrollAPI: Payroll operations (get salary, calculate, adjust)
    - DepartmentAPI: Department management (CRUD, set lead)
    - PositionAPI: Position management (CRUD)
    
    Total: 50+ API endpoints from backend
    
    Example usage:
        from api import APIClient
        
        # Initialize
        api = APIClient()
        
        # Login
        api.login_admin("admin", "password")
        
        # Check status
        if api.is_authenticated():
            print(f"Logged in as: {api.full_name}")
        
        # Use any API
        api.process_attendance(face_vector_b64="...")
        api.request_leave("2024-12-01", "FULL_DAY", "Personal")
        api.get_my_salary(12, 2024)
    """
    
    def __init__(self, base_url: str = "http://localhost:8080/api"):
        """
        Initialize Unified API Client
        
        Args:
            base_url: Backend API base URL (default: http://localhost:8080/api)
        """
        super().__init__(base_url)
    
    # ============ UTILITY METHODS ============
    
    def print_status(self):
        """Print current authentication status and user info"""
        if self.is_authenticated():
            print("=" * 60)
            print("AUTHENTICATION STATUS")
            print(f"  Name           : {self.full_name}")
            print(f"  Employee Code  : {self.employee_code}")
            print(f"  Role           : {self.user_role}")
            print(f"  Department     : {self.department}")
            print(f"  Position       : {self.position}")
            print(f"  Token          : {self.access_token[:30] if self.access_token else 'None'}...")
            print(f"  Authenticated  : {self.is_authenticated()}")
            print(f"  Is Admin       : {self.is_admin()}")
            print(f"  Is Employee    : {self.is_employee()}")
            print("=" * 60)
        else:
            print("✗ Not authenticated - Please login first")
    
    def health_check(self) -> dict:
        """
        Check health of all API services
        
        Returns:
            Dictionary containing health status of all services
        """
        health = {
            "shift": False,
            "attendance": False,
            "payroll": False
        }
        
        try:
            # Check shift time endpoint (public)
            shift_data = self.get_public_shift_time()
            health["shift"] = shift_data is not None
        except:
            pass
        
        try:
            # Check attendance summary (public)
            summary = self.get_today_summary()
            health["attendance"] = summary is not None
        except:
            pass
        
        try:
            # Check payroll service
            health["payroll"] = self.payroll_health_check()
        except:
            pass
        
        print("=" * 60)
        print("SYSTEM HEALTH CHECK")
        print(f"  Shift Service       : {'✓ OK' if health['shift'] else '✗ DOWN'}")
        print(f"  Attendance Service  : {'✓ OK' if health['attendance'] else '✗ DOWN'}")
        print(f"  Payroll Service     : {'✓ OK' if health['payroll'] else '✗ DOWN'}")
        print(f"  Overall Status      : {'✓ HEALTHY' if all(health.values()) else '✗ ISSUES DETECTED'}")
        print("=" * 60)
        
        return health
    
    def quick_login(self, username: str, password: str, role: str = "auto") -> bool:
        """
        Quick login with auto role detection or explicit role
        
        Args:
            username: Username (login ID or employee code)
            password: Password
            role: Role ("admin", "employee", or "auto" for auto-detection)
            
        Returns:
            True if login successful, False otherwise
        """
        if role.lower() == "admin":
            return self.login_admin(username, password)
        elif role.lower() == "employee":
            return self.login_employee(username, password)
        else:
            # Auto detection - try admin first, then employee
            return self.login(username, password)
    
    def require_auth(self, required_role: str = None) -> bool:
        """
        Check if authenticated and optionally check role
        
        Args:
            required_role: Required role ("ADMIN" or "EMPLOYEE") - optional
            
        Returns:
            True if requirements met, False otherwise
        """
        if not self.is_authenticated():
            print("✗ Error: Authentication required")
            return False
        
        if required_role:
            if required_role.upper() == "ADMIN" and not self.is_admin():
                print("✗ Error: Admin role required")
                return False
            elif required_role.upper() == "EMPLOYEE" and not self.is_employee():
                print("✗ Error: Employee role required")
                return False
        
        return True
    
    def get_api_info(self) -> dict:
        """
        Get information about available API endpoints
        
        Returns:
            Dictionary containing API information
        """
        return {
            "base_url": self.BASE_URL,
            "total_modules": 10,
            "total_endpoints": "50+",
            "modules": {
                "AuthAPI": {
                    "endpoints": 7,
                    "functions": ["login_admin", "login_employee", "logout", "refresh_token"]
                },
                "AdminAPI": {
                    "endpoints": 1,
                    "functions": ["admin_register_user"]
                },
                "UserAPI": {
                    "endpoints": 1,
                    "functions": ["employee_change_password"]
                },
                "AttendanceAPI": {
                    "endpoints": 7,
                    "functions": ["process_attendance", "register_face_vector", "manual_override", "reset_all_today", "delete_attendance_log", "get_today_summary", "get_public_dashboard"]
                },
                "ShiftAPI": {
                    "endpoints": 3,
                    "functions": ["set_shift_time", "get_public_shift_time", "get_current_shift_time"]
                },
                "LeaveAPI": {
                    "endpoints": 7,
                    "functions": ["request_leave", "get_my_leaves", "get_pending_leaves", "approve_leave", "reject_leave", "get_employee_leaves", "get_leaves_by_date"]
                },
                "OtAPI": {
                    "endpoints": 7,
                    "functions": ["create_ot_request", "get_my_ot_requests", "get_all_ot_requests", "get_ot_request_detail", "update_ot_request_status", "hard_delete_ot_request", "soft_delete_ot_request"]
                },
                "PayrollAPI": {
                    "endpoints": 6,
                    "functions": ["get_my_salary", "get_employee_salary", "get_all_payroll", "adjust_payroll", "calculate_payroll", "payroll_health_check"]
                },
                "DepartmentAPI": {
                    "endpoints": 6,
                    "functions": ["get_all_departments", "get_department_by_id", "create_department", "update_department", "delete_department", "set_department_lead"]
                },
                "PositionAPI": {
                    "endpoints": 5,
                    "functions": ["get_all_positions", "get_position_by_id", "create_position", "update_position", "delete_position"]
                }
            }
        }

__all__ = [
    'APIClient',
    'BaseAPIClient',
    'AuthAPI',
    'AdminAPI',
    'UserAPI',
    'AttendanceAPI',
    'ShiftAPI',
    'LeaveAPI',
    'OtAPI',
    'PayrollAPI',
    'DepartmentAPI',
    'PositionAPI'
]