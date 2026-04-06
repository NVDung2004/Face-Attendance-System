#!/usr/bin/env python
"""
COMPREHENSIVE TEST SUITE FOR FACE ATTENDANCE SYSTEM
====================================================

Tests all features:
1. Authentication (Login/Logout/Refresh Token)
2. Face Registration & Management
3. Attendance Processing (Clock In/Out)
4. Profile & Statistics
5. Admin Functions (View Logs, Summaries, Manual Override)
6. Overtime Management
7. Liveness Detection
8. Health Check

Usage:
    python test_comprehensive.py [test_type] [options]

Examples:
    python test_comprehensive.py all                        # Run all tests
    python test_comprehensive.py auth                       # Test authentication only
    python test_comprehensive.py face                       # Test face registration
    python test_comprehensive.py attendance                 # Test attendance
    python test_comprehensive.py admin                      # Test admin functions
    python test_comprehensive.py health                     # Test health check
    python test_comprehensive.py interactive                # Interactive test mode
"""

import sys
import os

# Add face-attendance-client/src to path for imports
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(project_root, 'face-attendance-client', 'src'))
sys.path.insert(0, os.path.dirname(__file__))

import json
import datetime
from typing import Dict, Any, Optional
from colorama import Fore, Back, Style, init

# Initialize colorama for colored output
init(autoreset=True)

from api.auth_api import AuthAPI
from api.face_api import FaceAPI
from api.attendance_api import AttendanceAPI
from api.profile_api import ProfileAPI
from api.admin_attendance_api import AdminAttendanceAPI
from api.employee_overtime_api import EmployeeOvertimeAPI
from api.shift_api import ShiftAPI
from api.user_api import UserAPI

class TestResult:
    """Store test results"""
    def __init__(self):
        self.total = 0
        self.passed = 0
        self.failed = 0
        self.results = []
    
    def add(self, test_name: str, passed: bool, message: str = ""):
        self.total += 1
        if passed:
            self.passed += 1
            status = f"{Fore.GREEN} PASS{Style.RESET_ALL}"
        else:
            self.failed += 1
            status = f"{Fore.RED} FAIL{Style.RESET_ALL}"
        
        self.results.append({
            'name': test_name,
            'passed': passed,
            'message': message
        })
        print(f"{status} {test_name}")
        if message:
            print(f"   └─ {message}")
    
    def summary(self):
        print("\n" + "="*70)
        print(f"{Fore.CYAN}TEST SUMMARY{Style.RESET_ALL}")
        print("="*70)
        print(f"Total:  {self.total}")
        print(f"{Fore.GREEN}Passed: {self.passed}{Style.RESET_ALL}")
        print(f"{Fore.RED}Failed: {self.failed}{Style.RESET_ALL}")
        if self.total > 0:
            percentage = (self.passed / self.total) * 100
            print(f"Success Rate: {percentage:.1f}%")
        print("="*70)

class ComprehensiveTest:
    """Main test suite"""
    
    def __init__(self):
        self.result = TestResult()
        self.auth_api = AuthAPI()
        self.face_api = FaceAPI()
        self.attendance_api = AttendanceAPI()
        self.profile_api = ProfileAPI()
        self.admin_api = AdminAttendanceAPI()
        self.overtime_api = EmployeeOvertimeAPI()
        self.shift_api = ShiftAPI()
        self.user_api = UserAPI()
        
        self.admin_user = None
        self.employee_user = None
        self.test_employee_code = "EMP001"  # Adjust based on your test data
        
    # ============ HEALTH CHECK ============
    
    def test_health_check(self):
        """Test health endpoint"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: HEALTH CHECK")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        try:
            response = self.auth_api._get_base_health()
            if response:
                self.result.add("Health Check", True, "Backend is running")
            else:
                self.result.add("Health Check", False, "Backend not responding")
        except Exception as e:
            self.result.add("Health Check", False, str(e))
    
    # ============ AUTHENTICATION TESTS ============
    
    def test_admin_login(self, login_id: str = "admin", password: str = "admin123"):
        """Test admin login"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: AUTHENTICATION")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        try:
            success = self.auth_api.login_admin(login_id, password)
            if success and self.auth_api.access_token:
                self.admin_user = {
                    'role': self.auth_api.user_role,
                    'employee_code': self.auth_api.employee_code,
                    'full_name': self.auth_api.full_name
                }
                self.result.add("Admin Login", True, 
                    f"Logged in as {self.auth_api.full_name}")
                return True
            else:
                self.result.add("Admin Login", False, "Login failed")
                return False
        except Exception as e:
            self.result.add("Admin Login", False, str(e))
            return False
    
    def test_employee_login(self, login_id: str = "EMP001", password: str = "emp123"):
        """Test employee login"""
        try:
            success = self.auth_api.login_user(login_id, password)
            if success and self.auth_api.access_token:
                self.employee_user = {
                    'role': self.auth_api.user_role,
                    'employee_code': self.auth_api.employee_code,
                    'full_name': self.auth_api.full_name
                }
                self.result.add("Employee Login", True, 
                    f"Logged in as {self.auth_api.full_name}")
                return True
            else:
                self.result.add("Employee Login", False, "Login failed")
                return False
        except Exception as e:
            self.result.add("Employee Login", False, str(e))
            return False
    
    def test_logout(self):
        """Test logout"""
        try:
            success = self.auth_api.logout()
            self.result.add("Logout", success, 
                "Logged out successfully" if success else "Logout failed")
            return success
        except Exception as e:
            self.result.add("Logout", False, str(e))
            return False
    
    def test_refresh_token(self):
        """Test refresh token"""
        if not self.auth_api.refresh_token:
            self.result.add("Refresh Token", False, "No refresh token available")
            return False
        
        try:
            success = self.auth_api.refresh_access_token()
            self.result.add("Refresh Token", success,
                "Token refreshed" if success else "Refresh failed")
            return success
        except Exception as e:
            self.result.add("Refresh Token", False, str(e))
            return False
    
    # ============ PROFILE TESTS ============
    
    def test_get_profile(self):
        """Test get user profile"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: PROFILE")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        try:
            profile = self.profile_api.get_my_profile()
            if profile and profile.get('fullName'):
                self.result.add("Get Profile", True, 
                    f"Profile: {profile.get('fullName')}")
                return True
            else:
                self.result.add("Get Profile", False, "Empty profile")
                return False
        except Exception as e:
            self.result.add("Get Profile", False, str(e))
            return False
    
    def test_get_today_status(self):
        """Test get today attendance status"""
        try:
            status = self.profile_api.get_today_status()
            if status:
                has_attendance = status.get('hasAttendance', False)
                status_display = status.get('statusDisplay', 'Unknown')
                self.result.add("Today Status", True,
                    f"Status: {status_display}")
                return True
            else:
                self.result.add("Today Status", False, "Failed to get status")
                return False
        except Exception as e:
            self.result.add("Today Status", False, str(e))
            return False
    
    def test_get_statistics(self):
        """Test get statistics"""
        try:
            stats = self.profile_api.get_statistics()
            if stats:
                total_days = stats.get('totalDays', 0)
                on_time = stats.get('onTimeDays', 0)
                self.result.add("Get Statistics", True,
                    f"Total: {total_days} days, On-time: {on_time} days")
                return True
            else:
                self.result.add("Get Statistics", False, "Empty stats")
                return False
        except Exception as e:
            self.result.add("Get Statistics", False, str(e))
            return False
    
    def test_get_attendance_history(self):
        """Test get attendance history"""
        try:
            history = self.profile_api.get_attendance_history()
            if history:
                count = len(history.get('records', []))
                self.result.add("Attendance History", True,
                    f"Retrieved {count} records")
                return True
            else:
                self.result.add("Attendance History", False, "Empty history")
                return False
        except Exception as e:
            self.result.add("Attendance History", False, str(e))
            return False
    
    # ============ ATTENDANCE TESTS ============
    
    def test_attendance_process(self, employee_code: str = None, face_vector: str = None):
        """Test attendance processing"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: ATTENDANCE")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        if not employee_code:
            employee_code = self.test_employee_code
        
        try:
            result = self.attendance_api.process_attendance(
                employee_code=employee_code,
                face_vector_b64=face_vector
            )
            
            if result:
                status = result.get('status', 'Unknown')
                action = result.get('action', 'Unknown')
                self.result.add("Attendance Process", True,
                    f"Status: {status}, Action: {action}")
                return True
            else:
                self.result.add("Attendance Process", False, "No response")
                return False
        except Exception as e:
            self.result.add("Attendance Process", False, str(e))
            return False
    
    def test_get_attendance_logs(self):
        """Test get attendance logs"""
        try:
            today = datetime.date.today().strftime("%Y-%m-%d")
            logs = self.attendance_api.get_logs_by_date(today)
            
            if logs is not None:
                count = len(logs) if isinstance(logs, list) else 0
                self.result.add("Get Attendance Logs", True,
                    f"Retrieved {count} logs")
                return True
            else:
                self.result.add("Get Attendance Logs", False, "Failed to get logs")
                return False
        except Exception as e:
            self.result.add("Get Attendance Logs", False, str(e))
            return False
    
    # ============ ADMIN FUNCTIONS ============
    
    def test_admin_daily_summary(self):
        """Test admin daily summary"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: ADMIN FUNCTIONS")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        try:
            today = datetime.date.today().strftime("%Y-%m-%d")
            summary = self.admin_api.get_attendance_summary_by_day(today)
            
            if summary:
                on_time = summary.get('onTimeCount', 0)
                late = summary.get('lateCount', 0)
                self.result.add("Daily Summary", True,
                    f"On-time: {on_time}, Late: {late}")
                return True
            else:
                self.result.add("Daily Summary", False, "Empty summary")
                return False
        except Exception as e:
            self.result.add("Daily Summary", False, str(e))
            return False
    
    def test_admin_monthly_summary(self):
        """Test admin monthly summary"""
        try:
            today = datetime.date.today()
            summary = self.admin_api.get_attendance_summary_by_month(
                today.year, today.month
            )
            
            if summary:
                on_time = summary.get('onTimeCount', 0)
                late = summary.get('lateCount', 0)
                self.result.add("Monthly Summary", True,
                    f"On-time: {on_time}, Late: {late}")
                return True
            else:
                self.result.add("Monthly Summary", False, "Empty summary")
                return False
        except Exception as e:
            self.result.add("Monthly Summary", False, str(e))
            return False
    
    def test_admin_daily_detail(self):
        """Test admin daily detail"""
        try:
            today = datetime.date.today().strftime("%Y-%m-%d")
            details = self.admin_api.get_attendance_detail_by_day(today)
            
            if details:
                count = len(details) if isinstance(details, list) else 0
                self.result.add("Daily Detail", True,
                    f"Retrieved {count} employee details")
                return True
            else:
                self.result.add("Daily Detail", False, "Empty details")
                return False
        except Exception as e:
            self.result.add("Daily Detail", False, str(e))
            return False
    
    def test_admin_monthly_detail(self):
        """Test admin monthly detail"""
        try:
            today = datetime.date.today()
            details = self.admin_api.get_attendance_detail_by_month(
                today.year, today.month
            )
            
            if details:
                count = len(details) if isinstance(details, list) else 0
                self.result.add("Monthly Detail", True,
                    f"Retrieved {count} employee details")
                return True
            else:
                self.result.add("Monthly Detail", False, "Empty details")
                return False
        except Exception as e:
            self.result.add("Monthly Detail", False, str(e))
            return False
    
    # ============ OVERTIME TESTS ============
    
    def test_get_overtime_requests(self):
        """Test get overtime requests"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: OVERTIME MANAGEMENT")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        try:
            requests_list = self.overtime_api.get_my_requests()
            
            if requests_list is not None:
                count = len(requests_list) if isinstance(requests_list, list) else 0
                self.result.add("Get OT Requests", True,
                    f"Retrieved {count} requests")
                return True
            else:
                self.result.add("Get OT Requests", False, "Failed to get requests")
                return False
        except Exception as e:
            self.result.add("Get OT Requests", False, str(e))
            return False
    
    # ============ FACE TESTS ============
    
    def test_face_registration(self, employee_code: str = None):
        """Test face registration"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: FACE MANAGEMENT")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        if not employee_code:
            employee_code = self.test_employee_code
        
        # Create a dummy face vector for testing (128 float values)
        dummy_vector = [0.1] * 128
        import base64
        import json
        face_vector_b64 = base64.b64encode(
            json.dumps(dummy_vector).encode()
        ).decode()
        
        try:
            success = self.face_api.register_face_vector(
                employee_code,
                face_vector_b64
            )
            
            self.result.add("Face Registration", success,
                "Face registered" if success else "Registration failed")
            return success
        except Exception as e:
            self.result.add("Face Registration", False, str(e))
            return False
    
    def test_face_deletion(self, employee_code: str = None):
        """Test face deletion"""
        if not employee_code:
            employee_code = self.test_employee_code
        
        try:
            success = self.face_api.delete_face_vector(employee_code)
            
            self.result.add("Face Deletion", success,
                "Face deleted" if success else "Deletion failed")
            return success
        except Exception as e:
            self.result.add("Face Deletion", False, str(e))
            return False
    
    # ============ SHIFT TESTS ============
    
    def test_get_shift_time(self):
        """Test get shift time"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: SHIFT MANAGEMENT")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        try:
            shift_info = self.shift_api.get_shift_time()
            
            if shift_info:
                check_in_time = shift_info.get('checkInTime', 'N/A')
                check_out_time = shift_info.get('checkOutTime', 'N/A')
                self.result.add("Get Shift Time", True,
                    f"Check-in: {check_in_time}, Check-out: {check_out_time}")
                return True
            else:
                self.result.add("Get Shift Time", False, "Empty shift info")
                return False
        except Exception as e:
            self.result.add("Get Shift Time", False, str(e))
            return False
    
    # ============ MAIN TEST RUNNERS ============
    
    def run_all_tests(self):
        """Run all tests"""
        print(f"\n{Fore.YELLOW}{Back.BLUE}")
        print("="*70)
        print(" COMPREHENSIVE FACE ATTENDANCE SYSTEM TEST SUITE")
        print("="*70)
        print(f"{Style.RESET_ALL}")
        
        # Health check
        self.test_health_check()
        
        # Authentication
        if self.test_admin_login():
            # Profile
            self.test_get_profile()
            self.test_get_today_status()
            self.test_get_statistics()
            self.test_get_attendance_history()
            
            # Attendance
            self.test_attendance_process()
            self.test_get_attendance_logs()
            
            # Admin
            self.test_admin_daily_summary()
            self.test_admin_monthly_summary()
            self.test_admin_daily_detail()
            self.test_admin_monthly_detail()
            
            # Shift
            self.test_get_shift_time()
            
            # Logout
            self.test_logout()
        
        # Test employee login
        if self.test_employee_login():
            self.test_get_overtime_requests()
            self.test_logout()
        
        self.result.summary()
    
    def run_specific_test(self, test_type: str):
        """Run specific test category"""
        test_type = test_type.lower()
        
        if test_type == "auth":
            self.test_admin_login()
            self.test_employee_login()
            self.test_refresh_token()
            self.test_logout()
        
        elif test_type == "profile":
            if self.test_admin_login():
                self.test_get_profile()
                self.test_get_today_status()
                self.test_get_statistics()
                self.test_get_attendance_history()
                self.test_logout()
        
        elif test_type == "attendance":
            if self.test_admin_login():
                self.test_attendance_process()
                self.test_get_attendance_logs()
                self.test_logout()
        
        elif test_type == "admin":
            if self.test_admin_login():
                self.test_admin_daily_summary()
                self.test_admin_monthly_summary()
                self.test_admin_daily_detail()
                self.test_admin_monthly_detail()
                self.test_logout()
        
        elif test_type == "face":
            if self.test_admin_login():
                self.test_face_registration()
                self.test_face_deletion()
                self.test_logout()
        
        elif test_type == "health":
            self.test_health_check()
        
        elif test_type == "shift":
            if self.test_admin_login():
                self.test_get_shift_time()
                self.test_logout()
        
        else:
            print(f"{Fore.RED}Unknown test type: {test_type}{Style.RESET_ALL}")
            print(f"Available: auth, profile, attendance, admin, face, health, shift, all")
            return
        
        self.result.summary()
    
    def run_interactive_test(self):
        """Interactive test mode"""
        print(f"\n{Fore.YELLOW}INTERACTIVE TEST MODE{Style.RESET_ALL}")
        print("="*70)
        
        while True:
            print("\nAvailable tests:")
            print("  1. Health Check")
            print("  2. Admin Login")
            print("  3. Employee Login")
            print("  4. Get Profile")
            print("  5. Process Attendance")
            print("  6. Admin Daily Summary")
            print("  7. Get Overtime Requests")
            print("  8. Face Registration")
            print("  9. Logout")
            print("  0. Exit")
            
            choice = input("\nSelect test (0-9): ").strip()
            
            if choice == "1":
                self.test_health_check()
            elif choice == "2":
                self.test_admin_login()
            elif choice == "3":
                self.test_employee_login()
            elif choice == "4":
                self.test_get_profile()
            elif choice == "5":
                self.test_attendance_process()
            elif choice == "6":
                self.test_admin_daily_summary()
            elif choice == "7":
                self.test_get_overtime_requests()
            elif choice == "8":
                employee_code = input("Enter employee code (default: EMP001): ").strip() or "EMP001"
                self.test_face_registration(employee_code)
            elif choice == "9":
                self.test_logout()
            elif choice == "0":
                print(f"{Fore.GREEN}Exiting...{Style.RESET_ALL}")
                break
            else:
                print(f"{Fore.RED}Invalid choice{Style.RESET_ALL}")
        
        self.result.summary()

def main():
    """Main entry point"""
    tester = ComprehensiveTest()
    
    if len(sys.argv) < 2:
        tester.run_all_tests()
    else:
        test_type = sys.argv[1]
        
        if test_type.lower() == "interactive":
            tester.run_interactive_test()
        else:
            tester.run_specific_test(test_type)

if __name__ == "__main__":
    main()
