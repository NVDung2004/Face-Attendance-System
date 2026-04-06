import requests
from typing import Optional
from .base_client import BaseAPIClient

class UserAPI(BaseAPIClient):  # ← PHẢI CÓ DÒNG NÀY  
    # ============ PASSWORD MANAGEMENT ============
    
    def employee_change_password(self, employee_code: str, old_password: str, new_password: str) -> bool:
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
            print(f" Password changed successfully")
            print(f"  Message: {data.get('message', 'Password updated')}")
            
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f" Password change failed: {error_msg}")
            return False
        except Exception as e:
            print(f" Error changing password: {e}")
            return False
    # ============ PROFILE ENDPOINTS (NEW) ============

def get_my_profile(self) -> dict:
    url = f"{self.BASE_URL}/profile/my-info"
    
    try:
        print("-> Getting my profile...")
        response = requests.get(
            url,
            headers=self._get_headers(),
            timeout=10
        )
        response.raise_for_status()
        
        data = response.json()
        print(f" Profile loaded: {data.get('fullName')} ({data.get('employeeCode')})")
        return data
        
    except requests.exceptions.HTTPError as e:
        error_msg = self._handle_error(e)
        print(f" Error loading profile: {error_msg}")
        return {}
    except Exception as e:
        print(f" Error: {e}")
        return {}

def get_today_status(self) -> dict:
    url = f"{self.BASE_URL}/profile/today-status"
    
    try:
        print("-> Getting today status...")
        response = requests.get(
            url,
            headers=self._get_headers(),
            timeout=10
        )
        response.raise_for_status()
        
        data = response.json()
        status = data.get('statusDisplay', 'N/A')
        print(f" Today status: {status}")
        return data
        
    except requests.exceptions.HTTPError as e:
        error_msg = self._handle_error(e)
        print(f" Error loading today status: {error_msg}")
        return {'hasAttendance': False, 'status': 'ERROR'}
    except Exception as e:
        print(f" Error: {e}")
        return {'hasAttendance': False, 'status': 'ERROR'}

def get_attendance_history(self, month: int = None, year: int = None) -> dict:
    url = f"{self.BASE_URL}/profile/attendance-history"
    
    params = {}
    if month:
        params['month'] = month
    if year:
        params['year'] = year
    
    try:
        print(f"-> Getting attendance history (month={month}, year={year})...")
        response = requests.get(
            url,
            headers=self._get_headers(),
            params=params,
            timeout=10
        )
        response.raise_for_status()
        
        data = response.json()
        attended = data.get('attendedDays', 0)
        total = data.get('totalDays', 0)
        print(f" History loaded: {attended}/{total} days")
        return data
        
    except requests.exceptions.HTTPError as e:
        error_msg = self._handle_error(e)
        print(f" Error loading history: {error_msg}")
        return {'calendar': [], 'totalDays': 0, 'attendedDays': 0}
    except Exception as e:
        print(f" Error: {e}")
        return {'calendar': [], 'totalDays': 0, 'attendedDays': 0}

def get_statistics(self) -> dict: 
    url = f"{self.BASE_URL}/profile/statistics"
    
    try:
        print("-> Getting statistics...")
        response = requests.get(
            url,
            headers=self._get_headers(),
            timeout=10
        )
        response.raise_for_status()
        
        data = response.json()
        on_time = data.get('onTimeDays', 0)
        total = data.get('totalDays', 0)
        print(f" Statistics: {on_time}/{total} on-time days")
        return data
        
    except requests.exceptions.HTTPError as e:
        error_msg = self._handle_error(e)
        print(f" Error loading statistics: {error_msg}")
        return {
            'totalDays': 0,
            'onTimeDays': 0,
            'lateDays': 0,
            'earlyLeaveDays': 0,
            'totalOtHours': 0.0,
            'performancePercent': 0
        }
    except Exception as e:
        print(f" Error: {e}")
        return {
            'totalDays': 0,
            'onTimeDays': 0,
            'lateDays': 0,
            'earlyLeaveDays': 0,
            'totalOtHours': 0.0,
            'performancePercent': 0
        }    