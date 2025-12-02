import requests
from typing import Optional, Dict, Any, List
from .base_client import BaseAPIClient

class PositionAPI(BaseAPIClient):
    """
    Position API - Position management (Admin only)
    
    Endpoints from:
    - PositionController.java (/api/admin/positions)
    """
    
    # ============ READ OPERATIONS ============
    
    def get_all_positions(self) -> List[Dict[str, Any]]:
        """
        Admin: Get all positions
        
        Backend endpoint: GET /api/admin/positions
        From: PositionController.java
        
        Returns:
            List of position dictionaries
        """
        url = f"{self.BASE_URL}/admin/positions"
        
        try:
            print(f"-> Fetching all positions...")
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Found {len(data)} positions")
            
            for pos in data:
                print(f"  • {pos.get('name')} (ID: {pos.get('positionId')}) - Dept: {pos.get('departmentName')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return []
        except Exception as e:
            print(f"✗ Error: {e}")
            return []
    
    def get_position_by_id(self, position_id: int) -> Optional[Dict[str, Any]]:
        """
        Admin: Get position by ID
        
        Backend endpoint: GET /api/admin/positions/{id}
        From: PositionController.java
        
        Args:
            position_id: Position ID
            
        Returns:
            Dictionary containing position data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/admin/positions/{position_id}"
        
        try:
            print(f"-> Fetching position ID: {position_id}...")
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Position found: {data.get('name')}")
            print(f"  Department: {data.get('departmentName')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    # ============ ADMIN CRUD OPERATIONS ============
    
    def create_position(self, name: str, department_id: int) -> Optional[Dict[str, Any]]:
        """
        Admin: Create new position
        
        Backend endpoint: POST /api/admin/positions
        From: PositionController.java
        
        Args:
            name: Position name
            department_id: Department ID
            
        Returns:
            Dictionary containing created position data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/admin/positions"
        
        payload = {
            "name": name,
            "departmentId": department_id
        }
        
        try:
            print(f"-> Creating position: {name}...")
            response = requests.post(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Position created successfully")
            print(f"  ID: {data.get('positionId')}")
            print(f"  Name: {data.get('name')}")
            print(f"  Department: {data.get('departmentName')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def update_position(self, position_id: int, name: str, department_id: int) -> Optional[Dict[str, Any]]:
        """
        Admin: Update position
        
        Backend endpoint: PUT /api/admin/positions/{id}
        From: PositionController.java
        
        Args:
            position_id: Position ID
            name: New position name
            department_id: New department ID
            
        Returns:
            Dictionary containing updated position data if successful, None otherwise
        """
        url = f"{self.BASE_URL}/admin/positions/{position_id}"
        
        payload = {
            "name": name,
            "departmentId": department_id
        }
        
        try:
            print(f"-> Updating position ID: {position_id}...")
            response = requests.put(url, headers=self._get_headers(), json=payload, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            print(f"✓ Position updated successfully")
            print(f"  Name: {data.get('name')}")
            print(f"  Department: {data.get('departmentName')}")
            
            return data
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return None
        except Exception as e:
            print(f"✗ Error: {e}")
            return None
    
    def delete_position(self, position_id: int) -> bool:
        """
        Admin: Delete position
        
        Backend endpoint: DELETE /api/admin/positions/{id}
        From: PositionController.java
        
        Args:
            position_id: Position ID
            
        Returns:
            True if successful, False otherwise
        """
        url = f"{self.BASE_URL}/admin/positions/{position_id}"
        
        try:
            print(f"-> Deleting position ID: {position_id}...")
            response = requests.delete(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            
            print(f"✓ Position deleted successfully")
            return True
            
        except requests.exceptions.HTTPError as e:
            error_msg = self._handle_error(e)
            print(f"✗ Error: {error_msg}")
            return False
        except Exception as e:
            print(f"✗ Error: {e}")
            return False