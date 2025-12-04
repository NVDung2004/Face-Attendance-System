import requests
from typing import Optional, Dict, Any
from .base_client import BaseAPIClient

class ShiftAPI(BaseAPIClient):
    """
    Shift API - Shift time management
    
    Endpoints from:
    - AttendanceController.java (/api/attendance/admin/set-shift-time, /api/attendance/shift-time)
    """
    
    # ============ SHIFT TIME MANAGEMENT ============
    
    def set_shift_time(self, start_time: str, end_time: str) -> bool:
        """
        Admin: Set global shift time for all employees
        
        Backend endpoint: POST /api/attendance/admin/set-shift-time
        From: AttendanceController.java
        
        Args:
            start_time: Start time in HH:MM format (e.g., "08:00")
            end_time: End time in HH:MM format (e.g., "17:00")
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.BASE_URL}/attendance/admin/set-shift-time"
        
        payload = {
            "startTime": start_time,
            "endTime": end_time
        }
        
        try:
            print(f"-> Setting shift time: {start_time} - {end_time}...")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ {data.get('message', 'Shift time updated successfully')}")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ HTTP Error: {error_msg}")
            print(f"✗ Status Code: {e.response.status_code}")
            print(f"✗ Response: {e.response.text}")
            return False
        except requests.exceptions.RequestException as e:
            print(f"✗ Request Error: {e}")
            return False
        except Exception as e:
            print(f"✗ Unexpected Error: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_public_shift_time(self) -> Optional[Dict[str, Any]]:
        """
        Public: Get current shift time (no authentication required)
        
        Backend endpoint: GET /api/attendance/shift-time
        From: AttendanceController.java
        
        Returns:
            Dictionary containing shift time data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/attendance/shift-time"
        
        try:
            print(f"-> Getting public shift time...")
            response = requests.get(
                url,
                headers={'Content-Type': 'application/json'},
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Public shift time retrieved:")
            print(f"  Start time: {data.get('startTime')}")
            print(f"  End time: {data.get('endTime')}")
            print(f"  Status: {data.get('status')}")
            print(f"  Last updated: {data.get('updatedAt')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def get_current_shift_time(self) -> Optional[Dict[str, Any]]:
        """
        Admin: Get current shift time configuration (with more details)
        
        Backend endpoint: GET /api/attendance/admin/shift-time
        From: AttendanceController.java
        
        Returns:
            Dictionary containing shift time data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/attendance/admin/shift-time"
        
        try:
            print(f"-> Getting admin shift time...")
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Admin shift time retrieved:")
            print(f"  Start time: {data.get('startTime')}")
            print(f"  End time: {data.get('endTime')}")
            print(f"  Last updated: {data.get('updatedAt')}")
            print(f"  Config ID: {data.get('id')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error getting admin shift time: {error_msg}")
            # Fallback to public endpoint
            print("-> Trying public endpoint instead...")
            return self.get_public_shift_time()
        except Exception as e:
            print(f"✗ Error: {e}")
            return self.get_public_shift_time()