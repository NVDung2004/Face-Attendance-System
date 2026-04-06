"""
Unified API Client for Face Attendance System
Simplified to 5 CORE modules only
"""

from .base_client import BaseAPIClient
from .auth_api import AuthAPI
from .admin_api import AdminAPI
from .user_api import UserAPI
from .attendance_api import AttendanceAPI
from .shift_api import ShiftAPI
from .profile_api import ProfileAPI 
from .admin_attendance_api import AdminAttendanceAPI
from.face_api import FaceAPI
from .employee_overtime_api import EmployeeOtAPI
class APIClient(
    AuthAPI,
    AdminAPI,
    UserAPI,
    AttendanceAPI,
    ShiftAPI,
    ProfileAPI ,
    AdminAttendanceAPI,
   FaceAPI,
    EmployeeOtAPI
):
    """
    Unified API Client - 5 Core Modules
    Focus: Authentication + Face Recognition + Attendance
    """
    
    def __init__(self, base_url: str = "http://localhost:8080/api"):
        super().__init__(base_url)
        AuthAPI.__init__(self, base_url)
        AdminAPI.__init__(self, base_url)
        UserAPI.__init__(self, base_url)
        AttendanceAPI.__init__(self, base_url)
        ShiftAPI.__init__(self, base_url)
        ProfileAPI.__init__(self, base_url)
        FaceAPI.__init__(self, base_url)
        AdminAttendanceAPI.__init__(self, base_url)
        EmployeeOtAPI.__init__(self, base_url)
        print(" APIClient initialized with 5 core modules!")
    
    def print_status(self):
        """Print authentication status"""
        if self.is_authenticated():
            print("=" * 60)
            print("AUTHENTICATION STATUS")
            print(f"  Name           : {self.full_name}")
            print(f"  Employee Code  : {self.employee_code}")
            print(f"  Role           : {self.user_role}")
            print(f"  Authenticated  : True")
            print("=" * 60)
        else:
            print(" Not authenticated - Please login first")
    
    def health_check(self) -> dict:
        """Check API health"""
        health = {"shift": False, "attendance": False, "backend": False}
        
        try:
            shift_data = self.get_public_shift_time()
            health["shift"] = shift_data is not None
        except:
            pass
        
        try:
            summary = self.get_today_summary()
            health["attendance"] = summary is not None
        except:
            pass
        
        health["backend"] = health["shift"] and health["attendance"]
        
        print("=" * 60)
        print("SYSTEM HEALTH CHECK")
        print(f"  Shift Service      : {' OK' if health['shift'] else ' DOWN'}")
        print(f"  Attendance Service : {' OK' if health['attendance'] else ' DOWN'}")
        print(f"  Backend Status     : {' HEALTHY' if health['backend'] else ' ISSUES'}")
        print("=" * 60)
        
        return health


__all__ = [
    'APIClient',
    'BaseAPIClient',
    'AuthAPI',
    'AdminAPI',
    'UserAPI',
    'AttendanceAPI',
    'ShiftAPI'
    'ProfileAPI',
    'AdminAttendanceAPI',
    'FaceAPI',
    'EmployeeOtAPI'
]