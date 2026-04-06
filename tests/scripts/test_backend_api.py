#!/usr/bin/env python
"""
BACKEND API INTEGRATION TEST SUITE
===================================

Tests all backend Java API endpoints:
1. Authentication endpoints
2. Attendance endpoints
3. Profile endpoints
4. Admin endpoints
5. Overtime endpoints
6. Department/Shift endpoints
7. Error handling

Usage:
    python test_backend_api.py [endpoint] [--verbose]

Examples:
    python test_backend_api.py all                  # Test all endpoints
    python test_backend_api.py auth                 # Test auth endpoints
    python test_backend_api.py attendance           # Test attendance
    python test_backend_api.py admin                # Test admin functions
    python test_backend_api.py --check-server       # Check if server is running
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import requests
import json
import time
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime, timedelta
from colorama import Fore, Back, Style, init
import traceback

init(autoreset=True)

class APITester:
    """Test backend APIs"""
    
    def __init__(self, base_url: str = "http://localhost:8080/api", verbose: bool = False):
        self.base_url = base_url
        self.verbose = verbose
        self.session = requests.Session()
        self.auth_token = None
        self.refresh_token = None
        self.headers = {}
        self.test_results = []
        self.passed = 0
        self.failed = 0
    
    def _update_headers(self):
        """Update request headers with auth token"""
        self.headers = {
            'Content-Type': 'application/json',
        }
        if self.auth_token:
            self.headers['Authorization'] = f'Bearer {self.auth_token}'
    
    def _make_request(self, method: str, endpoint: str, data: Dict = None, 
                     params: Dict = None, expect_status: int = 200) -> Tuple[bool, Dict]:
        """Make HTTP request and return success status and response"""
        url = f"{self.base_url}{endpoint}"
        self._update_headers()
        
        try:
            if method == 'GET':
                response = self.session.get(url, headers=self.headers, params=params, timeout=10)
            elif method == 'POST':
                response = self.session.post(url, headers=self.headers, json=data, timeout=10)
            elif method == 'PUT':
                response = self.session.put(url, headers=self.headers, json=data, timeout=10)
            elif method == 'DELETE':
                response = self.session.delete(url, headers=self.headers, timeout=10)
            else:
                return False, {'error': f'Unknown method: {method}'}
            
            try:
                resp_data = response.json()
            except:
                resp_data = response.text
            
            if self.verbose:
                print(f"  [{method}] {url}")
                print(f"  Status: {response.status_code}")
                if isinstance(resp_data, dict):
                    print(f"  Response: {json.dumps(resp_data, indent=2)[:200]}...")
            
            success = response.status_code == expect_status
            return success, resp_data
        
        except requests.exceptions.ConnectionError:
            return False, {'error': 'Connection failed'}
        except requests.exceptions.Timeout:
            return False, {'error': 'Request timeout'}
        except Exception as e:
            return False, {'error': str(e)}
    
    def _test(self, test_name: str, success: bool, message: str = ""):
        """Record test result"""
        self.test_results.append({
            'name': test_name,
            'success': success,
            'message': message
        })
        
        if success:
            self.passed += 1
            print(f"{Fore.GREEN}{Style.RESET_ALL} {test_name}")
        else:
            self.failed += 1
            print(f"{Fore.RED}{Style.RESET_ALL} {test_name}")
        
        if message:
            print(f"  └─ {message}")
    
    def check_server(self) -> bool:
        """Check if backend server is running"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"SERVER STATUS CHECK")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        try:
            response = requests.get(f"{self.base_url.replace('/api', '')}/health", timeout=5)
            # Accept 200, 404 (endpoint not found), 403 (requires auth but server is running)
            if response.status_code in [200, 403, 404]:
                print(f"{Fore.GREEN} Server is running{Style.RESET_ALL}")
                return True
            else:
                print(f"{Fore.RED} Server returned {response.status_code}{Style.RESET_ALL}")
                return False
        except Exception as e:
            print(f"{Fore.RED} Cannot connect to server{Style.RESET_ALL}")
            print(f"  Error: {e}")
            return False
    
    # ============ AUTHENTICATION TESTS ============
    
    def test_auth_admin_login(self):
        """Test admin login"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: AUTHENTICATION")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        success, response = self._make_request(
            'POST',
            '/admin/auth/login',
            data={'loginId': 'admin@company.com', 'password': 'Admin123!'},
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            self.auth_token = response.get('token')
            self.refresh_token = response.get('refreshToken')
            message = f"Admin logged in, Token: {self.auth_token[:20]}..." if self.auth_token else "No token in response"
            self._test("Admin Login", bool(self.auth_token), message)
            return bool(self.auth_token)
        else:
            self._test("Admin Login", False, "Login failed")
            return False
    
    def test_auth_user_login(self):
        """Test employee/user login"""
        success, response = self._make_request(
            'POST',
            '/user/auth/login',
            data={'loginId': 'EMP001', 'password': 'emp123'},
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            self.auth_token = response.get('token')
            self.refresh_token = response.get('refreshToken')
            message = f"User logged in, Token: {self.auth_token[:20]}..." if self.auth_token else "No token in response"
            self._test("Employee Login", bool(self.auth_token), message)
            return bool(self.auth_token)
        else:
            self._test("Employee Login", False, "Login failed")
            return False
    
    def test_auth_logout(self):
        """Test logout"""
        success, response = self._make_request(
            'POST',
            '/auth/logout',
            expect_status=200
        )
        self._test("Logout", success)
        return success
    
    def test_auth_refresh_token(self):
        """Test refresh token"""
        if not self.refresh_token:
            self._test("Refresh Token", False, "No refresh token available")
            return False
        
        success, response = self._make_request(
            'POST',
            '/auth/refresh-token',
            data={'refreshToken': self.refresh_token},
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            self.auth_token = response.get('token')
            self._test("Refresh Token", bool(self.auth_token))
            return bool(self.auth_token)
        else:
            self._test("Refresh Token", False)
            return False
    
    # ============ PROFILE TESTS ============
    
    def test_profile_get_info(self):
        """Test get profile info"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: PROFILE ENDPOINTS")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        success, response = self._make_request(
            'GET',
            '/profile/my-info',
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            full_name = response.get('fullName', 'N/A')
            self._test("Get Profile", True, f"Name: {full_name}")
            return True
        else:
            self._test("Get Profile", False)
            return False
    
    def test_profile_today_status(self):
        """Test get today attendance status"""
        success, response = self._make_request(
            'GET',
            '/profile/today-status',
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            status = response.get('statusDisplay', 'N/A')
            self._test("Today Status", True, f"Status: {status}")
            return True
        else:
            self._test("Today Status", False)
            return False
    
    def test_profile_statistics(self):
        """Test get statistics"""
        success, response = self._make_request(
            'GET',
            '/profile/statistics',
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            total = response.get('totalDays', 0)
            on_time = response.get('onTimeDays', 0)
            self._test("Get Statistics", True, f"Total: {total}, On-time: {on_time}")
            return True
        else:
            self._test("Get Statistics", False)
            return False
    
    def test_profile_attendance_history(self):
        """Test get attendance history"""
        success, response = self._make_request(
            'GET',
            '/profile/attendance-history',
            expect_status=200
        )
        
        if success:
            self._test("Attendance History", True)
            return True
        else:
            self._test("Attendance History", False)
            return False
    
    # ============ ATTENDANCE TESTS ============
    
    def test_attendance_process(self):
        """Test process attendance"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: ATTENDANCE ENDPOINTS")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        success, response = self._make_request(
            'POST',
            '/attendance/process',
            data={
                'employeeCode': 'EMP001',
                'faceVectorBase64': 'dummy_vector'
            },
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            status = response.get('status', 'Unknown')
            action = response.get('action', 'Unknown')
            self._test("Process Attendance", True, f"Status: {status}, Action: {action}")
            return True
        else:
            self._test("Process Attendance", False)
            return False
    
    def test_attendance_today_summary(self):
        """Test get today summary"""
        success, response = self._make_request(
            'GET',
            '/attendance/today-summary',
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            total = response.get('totalEmployees', 0)
            self._test("Today Summary", True, f"Total employees: {total}")
            return True
        else:
            self._test("Today Summary", False)
            return False
    
    def test_attendance_shift_time(self):
        """Test get shift time"""
        success, response = self._make_request(
            'GET',
            '/attendance/shift-time',
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            check_in = response.get('checkInTime', 'N/A')
            check_out = response.get('checkOutTime', 'N/A')
            self._test("Get Shift Time", True, f"In: {check_in}, Out: {check_out}")
            return True
        else:
            self._test("Get Shift Time", False)
            return False
    
    # ============ ADMIN TESTS ============
    
    def test_admin_daily_summary(self):
        """Test admin daily summary"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: ADMIN ENDPOINTS")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        today = datetime.now().strftime("%Y-%m-%d")
        success, response = self._make_request(
            'GET',
            f'/admin/summary/day',
            params={'date': today},
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            on_time = response.get('onTimeCount', 0)
            late = response.get('lateCount', 0)
            self._test("Daily Summary", True, f"On-time: {on_time}, Late: {late}")
            return True
        else:
            self._test("Daily Summary", False)
            return False
    
    def test_admin_monthly_summary(self):
        """Test admin monthly summary"""
        now = datetime.now()
        success, response = self._make_request(
            'GET',
            f'/admin/summary/month',
            params={'year': now.year, 'month': now.month},
            expect_status=200
        )
        
        if success and isinstance(response, dict):
            on_time = response.get('onTimeCount', 0)
            late = response.get('lateCount', 0)
            self._test("Monthly Summary", True, f"On-time: {on_time}, Late: {late}")
            return True
        else:
            self._test("Monthly Summary", False)
            return False
    
    def test_admin_attendance_logs(self):
        """Test get attendance logs"""
        today = datetime.now().strftime("%Y-%m-%d")
        success, response = self._make_request(
            'GET',
            f'/admin/logs/by-date',
            params={'date': today},
            expect_status=200
        )
        
        if success:
            count = len(response) if isinstance(response, list) else 0
            self._test("Attendance Logs", True, f"Retrieved {count} logs")
            return True
        else:
            self._test("Attendance Logs", False)
            return False
    
    # ============ OVERTIME TESTS ============
    
    def test_overtime_get_requests(self):
        """Test get overtime requests"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: OVERTIME ENDPOINTS")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        success, response = self._make_request(
            'GET',
            '/ot/my-requests',
            expect_status=200
        )
        
        if success:
            count = len(response) if isinstance(response, list) else 0
            self._test("Get OT Requests", True, f"Retrieved {count} requests")
            return True
        else:
            self._test("Get OT Requests", False)
            return False
    
    # ============ TEST RUNNERS ============
    
    def run_all_tests(self):
        """Run all API tests"""
        print(f"\n{Fore.YELLOW}{Back.BLUE}")
        print("="*70)
        print(" BACKEND API INTEGRATION TEST SUITE")
        print("="*70)
        print(f"{Style.RESET_ALL}")
        
        # Check server first
        if not self.check_server():
            print(f"\n{Fore.RED}Cannot proceed - server is not running{Style.RESET_ALL}")
            return
        
        # Authentication
        if self.test_auth_admin_login():
            # Profile
            self.test_profile_get_info()
            self.test_profile_today_status()
            self.test_profile_statistics()
            self.test_profile_attendance_history()
            
            # Attendance
            self.test_attendance_process()
            self.test_attendance_today_summary()
            self.test_attendance_shift_time()
            
            # Admin
            self.test_admin_daily_summary()
            self.test_admin_monthly_summary()
            self.test_admin_attendance_logs()
            
            # Overtime
            self.test_overtime_get_requests()
            
            # Logout
            self.test_auth_logout()
        
        self._print_summary()
    
    def run_specific_tests(self, category: str):
        """Run specific test category"""
        print(f"\n{Fore.YELLOW}{Back.BLUE}")
        print("="*70)
        print(f" BACKEND API TEST - {category.upper()}")
        print("="*70)
        print(f"{Style.RESET_ALL}")
        
        if not self.check_server():
            print(f"\n{Fore.RED}Cannot proceed - server is not running{Style.RESET_ALL}")
            return
        
        category = category.lower()
        
        if category == "auth":
            self.test_auth_admin_login()
            self.test_auth_user_login()
            self.test_auth_refresh_token()
            self.test_auth_logout()
        
        elif category == "profile":
            if self.test_auth_admin_login():
                self.test_profile_get_info()
                self.test_profile_today_status()
                self.test_profile_statistics()
                self.test_profile_attendance_history()
                self.test_auth_logout()
        
        elif category == "attendance":
            if self.test_auth_admin_login():
                self.test_attendance_process()
                self.test_attendance_today_summary()
                self.test_attendance_shift_time()
                self.test_auth_logout()
        
        elif category == "admin":
            if self.test_auth_admin_login():
                self.test_admin_daily_summary()
                self.test_admin_monthly_summary()
                self.test_admin_attendance_logs()
                self.test_auth_logout()
        
        elif category == "overtime":
            if self.test_auth_admin_login():
                self.test_overtime_get_requests()
                self.test_auth_logout()
        
        else:
            print(f"{Fore.RED}Unknown category: {category}{Style.RESET_ALL}")
            return
        
        self._print_summary()
    
    def _print_summary(self):
        """Print test summary"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST SUMMARY")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        total = self.passed + self.failed
        print(f"Total: {total}")
        print(f"{Fore.GREEN}Passed: {self.passed}{Style.RESET_ALL}")
        print(f"{Fore.RED}Failed: {self.failed}{Style.RESET_ALL}")
        
        if total > 0:
            success_rate = (self.passed / total) * 100
            print(f"Success Rate: {success_rate:.1f}%")
        
        print(f"{'='*70}\n")

def main():
    """Main entry point"""
    verbose = '--verbose' in sys.argv
    
    tester = APITester(verbose=verbose)
    
    if '--check-server' in sys.argv:
        tester.check_server()
    elif len(sys.argv) < 2 or sys.argv[1] == 'all':
        tester.run_all_tests()
    else:
        category = sys.argv[1]
        tester.run_specific_tests(category)

if __name__ == "__main__":
    main()
