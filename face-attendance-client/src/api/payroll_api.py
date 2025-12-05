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
        """Employee/Admin: Get my salary"""
        
        # ✅ TRY BOTH ENDPOINTS
        urls = [
            f"{self.BASE_URL}/payroll/my-salary",      # Option 1
            f"{self.BASE_URL}/salary/employee/my-salary"  # Option 2
        ]
        
        if month is None:
            month = datetime.now().month
        if year is None:
            year = datetime.now().year
        
        params = {
            "month": month,
            "year": year
        }
        
        for url in urls:
            try:
                print(f"-> Trying {url}...")
                response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                print(f"✓ Salary retrieved from {url}")
                print(f"  Employee: {data.get('employeeCode')} - {data.get('fullName')}")
                
                # ✅ SAFE FORMAT
                try:
                    base = data.get('baseSalary')
                    net = data.get('netSalary')
                    print(f"  Base: {float(base):,.0f} VND" if base else "  Base: N/A")
                    print(f"  Net: {float(net):,.0f} VND" if net else "  Net: N/A")
                except:
                    pass
                
                return data
            
            except requests.exceptions.HTTPError as e:
                if e.response.status_code == 404:
                    print(f"   404 - Trying next endpoint...")
                    continue
                else:
                    error_msg = self._handle_error(e)
                    print(f"✗ Error: {error_msg}")
                    return None
            except Exception as e:
                print(f"✗ Error: {e}")
                continue
        
        print("✗ All endpoints failed")
        return None
    
    # ============ ADMIN PAYROLL MANAGEMENT ============
    
    def get_employee_salary(self, employee_code: str, month: Optional[int] = None, year: Optional[int] = None) -> Optional[Dict[str, Any]]:
        """Admin: Get salary of any employee"""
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
            
            print(f"   Response status: {response.status_code}")
            
            response.raise_for_status()
            
            data = response.json()
            
            print(f"✓ Salary retrieved:")
            print(f"  Employee: {data.get('employeeCode')} - {data.get('fullName')}")
            
            # ✅ SAFE FORMAT
            try:
                total = data.get('totalSalary')
                total_str = f"{float(total):,.0f}" if total is not None else "N/A"
                print(f"  Total Salary: {total_str} VND")
            except:
                print(f"  Total Salary: N/A")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ HTTP Error: {error_msg}")
            print(f"   Response: {e.response.text if hasattr(e, 'response') else 'N/A'}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback
            traceback.print_exc()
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
            
            # ✅ FIX: KHÔNG FORMAT Ở ĐÂY - CHỈ PRINT SUMMARY
            if data:
                print(f"📊 Sample record keys: {list(data[0].keys())}")
                
                # Safe print first 5
                for i, record in enumerate(data[:5]):
                    emp_code = record.get('employeeCode', 'N/A')
                    full_name = record.get('fullName', 'N/A')
                    
                    # ✅ SAFE FORMAT
                    try:
                        net = record.get('netSalary')
                        net_str = f"{float(net):,.0f}" if net is not None else "N/A"
                    except:
                        net_str = "N/A"
                    
                    print(f"  {i+1}. {emp_code} - {full_name}: {net_str} VND")
                
                if len(data) > 5:
                    print(f"  ... and {len(data) - 5} more")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return []
        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def adjust_payroll(self, employee_code: str, month: int, year: int, adjustment_amount: float, reason: str) -> Optional[Dict[str, Any]]:
        """
        Admin: Adjust salary (increase/decrease)
        
        Backend endpoint: POST /api/payroll/adjust
        From: PayrollController.java
        
        Args:
            employee_code: Employee code
            month: Month (1-12)
            year: Year (e.g., 2024)
            adjustment_amount: Adjustment amount (positive = bonus, negative = deduction)
            reason: Reason for adjustment
            
        Returns:
            Dictionary containing updated salary data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/payroll/adjust"
        
        payload = {
            "employeeCode": employee_code,
            "month": month,
            "year": year,
            "adjustmentAmount": adjustment_amount,
            "reason": reason
        }
        
        try:
            print(f"-> Adjusting payroll for {employee_code} ({month}/{year})...")
            print(f"   Amount: {adjustment_amount:+,.0f} VND")
            print(f"   Reason: {reason}")
            print(f"   Payload: {payload}")
            
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            
            print(f"   Response status: {response.status_code}")
            print(f"   Response text: {response.text[:500]}")
            
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Payroll adjusted successfully")
            
            # ✅ SAFE FORMAT
            try:
                total = data.get('totalSalary') or data.get('netSalary')
                total_str = f"{float(total):,.0f}" if total is not None else "N/A"
                print(f"  New Total Salary: {total_str} VND")
            except:
                print(f"  New Total Salary: N/A")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            print(f"❌ HTTP Error {e.response.status_code}:")
            print(f"   Response: {e.response.text}")
            
            try:
                error_data = e.response.json()
                error_msg = error_data.get('message') or error_data.get('error') or str(error_data)
            except:
                error_msg = e.response.text or str(e)
            
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            import traceback
            traceback.print_exc()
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