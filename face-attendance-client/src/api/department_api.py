import requests
from typing import Optional, Dict, Any, List
from .base_client import BaseAPIClient

class DepartmentAPI(BaseAPIClient):
    """
    Department API - Department management
    
    Endpoints from:
    - DepartmentController.java (/api/departments)
    """
    
    # ============ READ OPERATIONS ============
    
    def get_all_departments(self) -> List[Dict[str, Any]]:
        """
        Get all departments (public endpoint - no authentication required)
        
        Backend endpoint: GET /api/departments
        From: DepartmentController.java
        
        Returns:
            List of department dictionaries
        """
        url = f"{self.BASE_URL}/departments"
        
        try:
            print(f"-> Fetching all departments...")
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} departments")
            
            for dept in data:
                print(f"  • {dept.get('name')} (ID: {dept.get('departmentId')})")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return []
        except Exception as e:
            print(f"✗ Error: {e}")
            return []
    
    def get_department_by_id(self, department_id: int) -> Optional[Dict[str, Any]]:
        """
        Get department by ID (requires authentication - ADMIN or EMPLOYEE)
        
        Backend endpoint: GET /api/departments/{id}
        From: DepartmentController.java
        
        Args:
            department_id: Department ID
            
        Returns:
            Dictionary containing department data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/departments/{department_id}"
        
        try:
            print(f"-> Fetching department ID: {department_id}...")
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Department found: {data.get('name')}")
            print(f"  Lead: {data.get('leadEmployeeCode', 'Not assigned')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    # ============ ADMIN OPERATIONS ============
    
    def create_department(self, name: str, lead_employee_code: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Admin: Create new department
        
        Backend endpoint: POST /api/departments
        From: DepartmentController.java
        
        Args:
            name: Department name
            lead_employee_code: Employee code of department lead (optional)
            
        Returns:
            Dictionary containing created department data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/departments"
        
        payload = {
            "name": name
        }
        
        if lead_employee_code:
            payload["leadEmployeeCode"] = lead_employee_code
        
        try:
            print(f"-> Creating department: {name}...")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Department created successfully")
            print(f"  ID: {data.get('departmentId')}")
            print(f"  Name: {data.get('name')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def update_department(self, department_id: int, name: str, lead_employee_code: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Admin: Update department
        
        Backend endpoint: PUT /api/departments/{id}
        From: DepartmentController.java
        
        Args:
            department_id: Department ID
            name: New department name
            lead_employee_code: New lead employee code (optional)
            
        Returns:
            Dictionary containing updated department data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/departments/{department_id}"
        
        payload = {
            "name": name
        }
        
        if lead_employee_code:
            payload["leadEmployeeCode"] = lead_employee_code
        
        try:
            print(f"-> Updating department ID: {department_id}...")
            response = requests.put(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Department updated successfully")
            print(f"  Name: {data.get('name')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def delete_department(self, department_id: int) -> bool:
        """
        Admin: Delete department
        
        Backend endpoint: DELETE /api/departments/{id}
        From: DepartmentController.java
        
        Args:
            department_id: Department ID
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.BASE_URL}/departments/{department_id}"
        
        try:
            print(f"-> Deleting department ID: {department_id}...")
            response = requests.delete(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            print(f"✓ Department deleted successfully")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False
    
    def set_department_lead(self, department_id: int, employee_code: str) -> bool:
        """
        Admin: Set department lead (assign lead employee to department)
        
        Backend endpoint: POST /api/departments/{deptId}/set-lead
        From: DepartmentController.java
        
        Args:
            department_id: Department ID
            employee_code: Employee code of the person to be assigned as lead
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.BASE_URL}/departments/{department_id}/set-lead"
        
        payload = {
            "employeeCode": employee_code
        }
        
        try:
            print(f"-> Setting department lead: {employee_code} for department ID: {department_id}...")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            message = response.text
            print(f"✓ {message}")
            
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False