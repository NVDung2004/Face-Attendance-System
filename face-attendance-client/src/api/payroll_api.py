import requests
from typing import Optional, Dict, Any, List
from datetime import datetime
from .base_client import BaseAPIClient

class PayrollAPI(BaseAPIClient):
    """
    Payroll API - Salary management
    
    Endpoints from:
    - PayrollController.java (/api/payroll/*)
    """
    
    # ============ EMPLOYEE SALARY ============
    
    def get_my_salary(self, month: Optional[int] = None, year: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Employee/Admin: Get my salary
        
        Backend endpoint: GET /api/payroll/my-salary
        From: PayrollController.java
        
        Args:
            month: Month (1-12), default: current month
            year: Year (e.g., 2024), default: current year
            
        Returns:
            Dictionary containing salary data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/payroll/my-salary"
        
        if month is None:
            month = datetime.now().month
        if year is None:
            year = datetime.now().year
        
        params = {
            "month": month,
            "year": year
        }
        
        try:
            print(f"-> Fetching my salary for {month}/{year}...")
            response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Salary retrieved:")
            print(f"  Employee: {data.get('employeeCode')} - {data.get('fullName')}")
            print(f"  Base Salary: {data.get('baseSalary'):,} VND")
            print(f"  Total Salary: {data.get('totalSalary'):,} VND")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    # ============ ADMIN PAYROLL MANAGEMENT ============
    
    def get_employee_salary(self, employee_code: str, month: Optional[int] = None, year: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Admin: Get salary of any employee
        
        Backend endpoint: GET /api/payroll/{employeeCode}
        From: PayrollController.java
        
        Args:
            employee_code: Employee code
            month: Month (1-12), default: current month
            year: Year (e.g., 2024), default: current year
            
        Returns:
            Dictionary containing salary data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/payroll/{employee_code}"
        
        if month is None:
            month = datetime.now().month
        if year is None:
            year = datetime.now().year
        
        params = {
            "month": month,
            "year": year
        }
        
        try:
            print(f"-> Fetching salary for {employee_code} ({month}/{year})...")
            response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Salary retrieved:")
            print(f"  Employee: {data.get('employeeCode')} - {data.get('fullName')}")
            print(f"  Total Salary: {data.get('totalSalary'):,} VND")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def get_all_payroll(self, month: Optional[int] = None, year: Optional[int] = None, page: int = 0, size: int = 50) -> List[Dict[str, Any]]:
        """
        Admin: Get company-wide payroll (with pagination)
        
        Backend endpoint: GET /api/payroll/all
        From: PayrollController.java
        
        Args:
            month: Month (1-12), default: current month
            year: Year (e.g., 2024), default: current year
            page: Page number (default: 0)
            size: Page size (default: 50)
            
        Returns:
            List of payroll dictionaries
        """
        url = f"{self.BASE_URL}/payroll/all"
        
        if month is None:
            month = datetime.now().month
        if year is None:
            year = datetime.now().year
        
        params = {
            "month": month,
            "year": year,
            "page": page,
            "size": size
        }
        
        try:
            print(f"-> Fetching all payroll for {month}/{year} (page {page}, size {size})...")
            response = requests.get(url, headers=self._get_headers(), params=params, timeout=15)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} payroll records")
            
            # Show first 5
            for record in data[:5]:
                print(f"  • {record.get('employeeCode')} - {record.get('fullName')}: {record.get('totalSalary'):,} VND")
            
            if len(data) > 5:
                print(f"  ... and {len(data) - 5} more")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return []
        except Exception as e:
            print(f"✗ Error: {e}")
            return []
    
    def adjust_payroll(self, employee_code: str, month: int, year: int,
                      bonus: Optional[float] = None, deduction: Optional[float] = None, note: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Admin: Adjust salary (bonus/deduction)
        
        Backend endpoint: POST /api/payroll/adjust
        From: PayrollController.java
        
        Args:
            employee_code: Employee code
            month: Month (1-12)
            year: Year (e.g., 2024)
            bonus: Bonus amount (optional)
            deduction: Deduction amount (optional)
            note: Note for adjustment (optional)
            
        Returns:
            Dictionary containing updated salary data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/payroll/adjust"
        
        payload = {
            "employeeCode": employee_code,
            "month": month,
            "year": year
        }
        
        if bonus is not None:
            payload["bonus"] = bonus
        if deduction is not None:
            payload["deduction"] = deduction
        if note is not None:
            payload["note"] = note
        
        try:
            print(f"-> Adjusting payroll for {employee_code} ({month}/{year})...")
            if bonus:
                print(f"   Bonus: +{bonus:,} VND")
            if deduction:
                print(f"   Deduction: -{deduction:,} VND")
            
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Payroll adjusted successfully")
            print(f"  New Total Salary: {data.get('totalSalary'):,} VND")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def calculate_payroll(self, employee_code: str, month: Optional[int] = None, year: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """
        Admin: Calculate detailed payroll for an employee
        
        Backend endpoint: GET /api/payroll/calculate
        From: PayrollController.java
        
        Args:
            employee_code: Employee code
            month: Month (1-12), default: current month
            year: Year (e.g., 2024), default: current year
            
        Returns:
            Dictionary containing detailed payroll calculation if successful, None otherwise
        """
        url = f"{self.BASE_URL}/payroll/calculate"
        
        if month is None:
            month = datetime.now().month
        if year is None:
            year = datetime.now().year
        
        params = {
            "employeeCode": employee_code,
            "month": month,
            "year": year
        }
        
        try:
            print(f"-> Calculating payroll for {employee_code} ({month}/{year})...")
            response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Payroll calculated successfully")
            print(f"  Employee: {data.get('employeeCode')} - {data.get('fullName')}")
            print(f"  Base Salary: {data.get('baseSalary'):,} VND")
            print(f"  Bonus: {data.get('bonus', 0):,} VND")
            print(f"  Deduction: {data.get('deduction', 0):,} VND")
            print(f"  Total Salary: {data.get('totalSalary'):,} VND")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    # ============ HEALTH CHECK ============
    
    def payroll_health_check(self) -> bool:
        """
        Check if Payroll Service is running
        
        Backend endpoint: GET /api/payroll/health
        From: PayrollController.java
        
        Returns:
            True if service is running, False otherwise
        """
        url = f"{self.BASE_URL}/payroll/health"
        
        try:
            print("-> Checking payroll service health...")
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            print(f"✓ Payroll service is running: {response.text}")
            return True
            
        except Exception as e:
            print(f"✗ Payroll service error: {e}")
            return False