import requests
from typing import Dict, Any, Optional
from .base_client import BaseAPIClient


class AdminAPI(BaseAPIClient):
    
    # ============ USER REGISTRATION ============
     
    def admin_register_user(self, user_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        url = f"{self.BASE_URL}/admin/auth/register"
        
        try:
            print(f"-> Creating user: {user_data.get('fullName')}...")
            print(f"📤 API URL: {url}")
            
            response = requests.post(
                url, 
                headers=self._get_headers(), 
                json=user_data, 
                timeout=10
            )
            
            print(f"📥 Response Status: {response.status_code}")
            response.raise_for_status()
            
            data = response.json()
            print(f" User created successfully")
            print(f"  Employee Code: {data.get('employeeCode')}")
            print(f"  Full Name: {data.get('fullName')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f" HTTP Error: {e.response.status_code}")
            try:
                error_data = e.response.json()
                print(f" Error Detail: {error_data}")
            except:
                print(f" Error Text: {e.response.text}")
            return None
        except Exception as e:
            print(f" Exception: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    
    # ============ DEPARTMENT & POSITION ============
    
    def get_all_departments(self) -> list:
        url = f"{self.BASE_URL}/departments"
        
        try:
            response = requests.get(
                url, 
                headers=self._get_headers(), 
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f" Error loading departments: {e}")
            return []
    
    def get_all_positions(self) -> list:
        url = f"{self.BASE_URL}/admin/positions"
        
        try:
            response = requests.get(
                url, 
                headers=self._get_headers(), 
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f" Error loading positions: {e}")
            return []
    
    def get_users_status(self) -> list:
        url = f"{self.BASE_URL}/admin/auth/users-status" 
        
        try:
            print(f"-> Loading user status list...")
            response = requests.get(
                url, 
                headers=self._get_headers(), 
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f" Loaded {len(data)} users status")
            return data
            
        except Exception as e:
            print(f" Error loading user status: {e}")
            return []
    
    # ============ PASSWORD MANAGEMENT ============
    
    def reset_password(self, employee_code: str, new_password: str) -> dict:
        """Admin: Reset password for an employee (no old password required)"""
        url = f"{self.BASE_URL}/admin/auth/reset-password"
        payload = {
            "employeeCode": employee_code,
            "newPassword": new_password
        }
        try:
            print(f"-> Resetting password for {employee_code}...")
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            print(f" Password reset for {employee_code}")
            return data
        except Exception as e:
            print(f" Error resetting password: {e}")
            return {"success": False, "error": str(e)}

    def change_password(self, employee_code: str, old_password: str, new_password: str) -> dict:
        """Admin: Change own password (requires old password)"""
        url = f"{self.BASE_URL}/admin/auth/change-password"
        payload = {
            "employeeCode": employee_code,
            "oldPassword": old_password,
            "newPassword": new_password
        }
        try:
            print(f"-> Changing password for {employee_code}...")
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            print(f" Password changed for {employee_code}")
            return data
        except Exception as e:
            print(f" Error changing password: {e}")
            return {"success": False, "error": str(e)}

    # ============ USER MANAGEMENT ============

    def update_user(self, user_id: str, user_data: Dict[str, Any]) -> dict:
        """Admin: Update user information"""
        url = f"{self.BASE_URL}/admin/auth/users/{user_id}"
        
        try:
            print(f"-> Updating user: {user_id}...")
            print(f"📤 API URL: {url}")
            
            response = requests.put(
                url,
                headers=self._get_headers(),
                json=user_data,
                timeout=10
            )
            
            print(f"📥 Response Status: {response.status_code}")
            response.raise_for_status()
            
            data = response.json()
            print(f" User updated successfully")
            print(f"  Full Name: {data.get('fullName')}")
            print(f"  Email: {data.get('email')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f" HTTP Error: {e.response.status_code}")
            try:
                error_data = e.response.json()
                print(f" Error Detail: {error_data}")
            except:
                print(f" Error Text: {e.response.text}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            print(f" Exception: {type(e).__name__}: {e}")
            return {"success": False, "error": str(e)}

    def disable_user(self, user_id: str) -> dict:
        """Admin: Disable (deactivate) user"""
        url = f"{self.BASE_URL}/admin/auth/users/{user_id}/disable"
        
        try:
            print(f"-> Disabling user: {user_id}...")
            print(f"📤 API URL: {url}")
            
            response = requests.post(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            
            print(f"📥 Response Status: {response.status_code}")
            response.raise_for_status()
            
            data = response.json()
            print(f" User disabled successfully")
            print(f"  Employee Code: {data.get('employeeCode')}")
            print(f"  Status: {data.get('status')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f" HTTP Error: {e.response.status_code}")
            try:
                error_data = e.response.json()
                print(f" Error Detail: {error_data}")
            except:
                print(f" Error Text: {e.response.text}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            print(f" Exception: {type(e).__name__}: {e}")
            return {"success": False, "error": str(e)}

    def get_all_employees(self) -> list:
        """Admin: Get all employees in the company"""
        url = f"{self.BASE_URL}/admin/auth/employees"
        
        try:
            print(f"-> Loading all employees...")
            response = requests.get(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f" Loaded {len(data)} employees")
            return data
            
        except Exception as e:
            print(f" Error loading employees: {e}")
            return []

    def get_job_levels_by_dept_and_pos(self, dept_id: int, pos_id: int) -> list:
        """Admin: Get job levels for a department and position"""
        url = f"{self.BASE_URL}/admin/auth/job-levels"
        params = {"deptId": dept_id, "posId": pos_id}
        
        try:
            print(f"-> Loading job levels for dept {dept_id}, pos {pos_id}...")
            response = requests.get(
                url,
                headers=self._get_headers(),
                params=params,
                timeout=10
            )
            response.raise_for_status()
            
            data = response.json()
            print(f" Loaded {len(data)} job levels")
            return data
            
        except Exception as e:
            print(f" Error loading job levels: {e}")
            return []

    def enable_user(self, user_id: str) -> dict:
        """Admin: Enable (reactivate) user"""
        url = f"{self.BASE_URL}/admin/auth/users/{user_id}/enable"
        
        try:
            print(f"-> Enabling user: {user_id}...")
            print(f"📤 API URL: {url}")
            
            response = requests.post(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            
            print(f"📥 Response Status: {response.status_code}")
            response.raise_for_status()
            
            data = response.json()
            print(f" User enabled successfully")
            print(f"  Employee Code: {data.get('employeeCode')}")
            print(f"  Status: {data.get('status')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f" HTTP Error: {e.response.status_code}")
            try:
                error_data = e.response.json()
                print(f" Error Detail: {error_data}")
            except:
                print(f" Error Text: {e.response.text}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            print(f" Exception: {type(e).__name__}: {e}")
            return {"success": False, "error": str(e)}

    def delete_user(self, user_id: str) -> dict:
        """Admin: Delete user permanently"""
        url = f"{self.BASE_URL}/admin/auth/users/{user_id}"
        
        try:
            print(f"-> Deleting user: {user_id}...")
            print(f"📤 API URL: {url}")
            
            response = requests.delete(
                url,
                headers=self._get_headers(),
                timeout=10
            )
            
            print(f"📥 Response Status: {response.status_code}")
            response.raise_for_status()
            
            data = response.json()
            print(f" User deleted successfully")
            print(f"  Employee Code: {data.get('employeeCode')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f" HTTP Error: {e.response.status_code}")
            try:
                error_data = e.response.json()
                print(f" Error Detail: {error_data}")
            except:
                print(f" Error Text: {e.response.text}")
            return {"success": False, "error": str(e)}
        except Exception as e:
            print(f" Exception: {type(e).__name__}: {e}")
            return {"success": False, "error": str(e)}