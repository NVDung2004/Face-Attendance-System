"""Profile API - Separate module for profile endpoints"""

from typing import Optional, Dict, Any
import requests
from .base_client import BaseAPIClient


class ProfileAPI(BaseAPIClient):
    
    def get_my_profile(self) -> dict:
        """Get current user profile"""
        url = f"{self.BASE_URL}/profile/my-info"
        
        try:
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            data = response.json()
            print(f" Profile loaded: {data.get('fullName')}")
            return data
        except Exception as e:
            print(f" Error: {e}")
            return {}
    
    def get_today_status(self) -> dict:
        """Get today attendance status"""
        url = f"{self.BASE_URL}/profile/today-status"
        
        try:
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            data = response.json()
            print(f" Today status: {data.get('statusDisplay')}")
            return data
        except Exception as e:
            print(f" Error: {e}")
            return {'hasAttendance': False}
    
    def get_statistics(self) -> dict:
        """Get monthly statistics"""
        url = f"{self.BASE_URL}/profile/statistics"
        
        try:
            response = requests.get(url, headers=self._get_headers(), timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f" Error: {e}")
            return {'totalDays': 0, 'onTimeDays': 0}
    
    def get_attendance_history(self, month=None, year=None) -> dict:
        """Get attendance history"""
        url = f"{self.BASE_URL}/profile/attendance-history"
        params = {}
        if month: params['month'] = month
        if year: params['year'] = year
        
        try:
            response = requests.get(url, headers=self._get_headers(), params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f" Error: {e}")
            return {'calendar': []}