"""Attendance API - OPTIMIZED VERSION"""
import requests
from .base_client import BaseAPIClient
import datetime

class AttendanceAPI(BaseAPIClient):
 
    def process_attendance(self, employee_code=None, face_vector_b64=None):
        
        url = f"{self.BASE_URL}/attendance/process"
        payload = {
            "employeeCode": employee_code if employee_code else None,
            "faceVectorBase64": face_vector_b64
        }
        
        try:
            #  OPTIMIZATION 1: Remove print before request
            # print("-> Sending attendance request (Auto Mode)...")
            
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=20
            )
            
            if response.status_code == 200:
                #  OPTIMIZATION 2: Parse JSON first
                data = response.json()
                
                #  OPTIMIZATION 3: Only print summary (1 line instead of 6)
                # Remove all these prints:
                # print(f" Attendance processed successfully")
                # print(f"  Employee: {data.get('employeeCode', 'N/A')}")
                # print(f"  Name: {data.get('fullName', 'N/A')}")
                # print(f"  Action: {data.get('action', 'N/A')}")
                # print(f"  Time: {data.get('timestamp', 'N/A')}")
                # print(f"  Status: {data.get('status', 'N/A')}")
                
                #  NEW: Single line summary (optional - comment out for max speed)
                # print(f" {data.get('fullName', 'N/A')} - {data.get('attendanceStatus', 'N/A')}")
                
                return data
                
            elif response.status_code == 404:
                print(f" Employee not found or face not registered")
                return None
                
            elif response.status_code == 400:
                print(f"Bad request - Invalid data")
                try:
                    error = response.json()
                    print(f"   Error: {error}")
                except:
                    print(f"   Response: {response.text}")
                return None
                
            else:
                print(f"Attendance failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return None
                
        except requests.exceptions.Timeout:
            print(f" API Timeout (20s)")
            return None
            
        except Exception as e:
            print(f" Attendance API error: {e}")
            import traceback
            traceback.print_exc()
            return None

    def get_logs_by_date(self, date_str):
        """Get attendance logs by date - UNCHANGED"""
        today = datetime.date.today().strftime("%Y-%m-%d")
        print(f"DEBUG: Requesting logs for {date_str} (Today is {today})")

        url = f"{self.BASE_URL}/admin/logs/by-date"
        params = {'date': date_str}
        
        try:
            response = requests.get(url, headers=self._get_headers(), params=params, timeout=15)
            
            if response.status_code == 200:
                all_logs = response.json()
                print(f"DEBUG: Total logs received: {len(all_logs)} for date {date_str}")
                return all_logs
            
            elif response.status_code == 404:
                print(f" API Error: 404 Not Found for {url}?date={date_str}")
                return []
            
            else:
                print(f" API Error: {response.status_code}")
                return []
                
        except Exception as e:
            print(f" Exception fetching logs: {e}")
            return []