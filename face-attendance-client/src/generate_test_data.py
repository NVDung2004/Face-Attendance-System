#!/usr/bin/env python
"""
Test Data Generator for Face Attendance System

Generates sample test data for testing purposes:
- Test user accounts
- Test employee data
- Test attendance records
- Test overtime requests
- Sample face vectors
- Sample shift configurations

Usage:
    python generate_test_data.py [action] [options]

Examples:
    python generate_test_data.py show           # Show test data
    python generate_test_data.py create         # Create test data in DB
    python generate_test_data.py export json    # Export as JSON
"""

import sys
import os
import json
from datetime import datetime, timedelta
import base64
import numpy as np

# Sample test data structure
TEST_DATA = {
    'admin_users': [
        {
            'username': 'admin',
            'password': 'admin123',
            'email': 'admin@fac.local',
            'fullName': 'Administrator',
            'role': 'ADMIN',
            'department': 'Administration',
            'position': 'System Administrator',
            'phone': '0123456789',
            'active': True
        },
        {
            'username': 'manager',
            'password': 'manager123',
            'email': 'manager@fac.local',
            'fullName': 'Department Manager',
            'role': 'MANAGER',
            'department': 'HR',
            'position': 'HR Manager',
            'phone': '0123456790',
            'active': True
        }
    ],
    
    'employees': [
        {
            'employeeCode': 'EMP001',
            'fullName': 'John Smith',
            'email': 'john.smith@fac.local',
            'phone': '0987654321',
            'department': 'Software Development',
            'position': 'Software Engineer',
            'joinDate': '2023-01-15',
            'salary': 15000000,
            'status': 'ACTIVE',
            'password': 'emp123'
        },
        {
            'employeeCode': 'EMP002',
            'fullName': 'Jane Doe',
            'email': 'jane.doe@fac.local',
            'phone': '0987654322',
            'department': 'Software Development',
            'position': 'Software Engineer',
            'joinDate': '2023-02-15',
            'salary': 15000000,
            'status': 'ACTIVE',
            'password': 'emp123'
        },
        {
            'employeeCode': 'EMP003',
            'fullName': 'Bob Wilson',
            'email': 'bob.wilson@fac.local',
            'phone': '0987654323',
            'department': 'QA',
            'position': 'QA Engineer',
            'joinDate': '2023-03-15',
            'salary': 13000000,
            'status': 'ACTIVE',
            'password': 'emp123'
        },
        {
            'employeeCode': 'EMP004',
            'fullName': 'Alice Johnson',
            'email': 'alice.johnson@fac.local',
            'phone': '0987654324',
            'department': 'HR',
            'position': 'HR Specialist',
            'joinDate': '2023-04-15',
            'salary': 12000000,
            'status': 'ACTIVE',
            'password': 'emp123'
        },
        {
            'employeeCode': 'EMP005',
            'fullName': 'Charlie Brown',
            'email': 'charlie.brown@fac.local',
            'phone': '0987654325',
            'department': 'Operations',
            'position': 'Operations Manager',
            'joinDate': '2023-05-15',
            'salary': 14000000,
            'status': 'ACTIVE',
            'password': 'emp123'
        }
    ],
    
    'departments': [
        {
            'id': 1,
            'name': 'Software Development',
            'description': 'Backend and frontend development team',
            'lead': 'EMP001',
            'budget': 100000000,
            'active': True
        },
        {
            'id': 2,
            'name': 'QA',
            'description': 'Quality assurance and testing team',
            'lead': 'EMP003',
            'budget': 50000000,
            'active': True
        },
        {
            'id': 3,
            'name': 'HR',
            'description': 'Human resources and administration',
            'lead': 'EMP004',
            'budget': 30000000,
            'active': True
        },
        {
            'id': 4,
            'name': 'Operations',
            'description': 'Operations and logistics',
            'lead': 'EMP005',
            'budget': 40000000,
            'active': True
        }
    ],
    
    'shifts': [
        {
            'id': 1,
            'name': 'Morning Shift',
            'startTime': '08:00',
            'endTime': '17:00',
            'checkInTime': '08:00',
            'checkOutTime': '17:00',
            'breakDuration': 60,
            'lateThreshold': 10,
            'active': True
        },
        {
            'id': 2,
            'name': 'Afternoon Shift',
            'startTime': '12:00',
            'endTime': '21:00',
            'checkInTime': '12:00',
            'checkOutTime': '21:00',
            'breakDuration': 60,
            'lateThreshold': 10,
            'active': True
        },
        {
            'id': 3,
            'name': 'Night Shift',
            'startTime': '20:00',
            'endTime': '05:00',
            'checkInTime': '20:00',
            'checkOutTime': '05:00',
            'breakDuration': 60,
            'lateThreshold': 10,
            'active': True
        }
    ],
    
    'sample_attendance_records': [
        {
            'employeeCode': 'EMP001',
            'action': 'CHECK_IN',
            'timestamp': datetime.now().strftime('%Y-%m-%d 08:05'),
            'status': 'ON_TIME',
            'liveScore': 95,
            'confidence': 0.98
        },
        {
            'employeeCode': 'EMP001',
            'action': 'CHECK_OUT',
            'timestamp': datetime.now().strftime('%Y-%m-%d 17:00'),
            'status': 'ON_TIME',
            'liveScore': 93,
            'confidence': 0.97
        },
        {
            'employeeCode': 'EMP002',
            'action': 'CHECK_IN',
            'timestamp': datetime.now().strftime('%Y-%m-%d 08:15'),
            'status': 'LATE',
            'liveScore': 91,
            'confidence': 0.96
        },
        {
            'employeeCode': 'EMP003',
            'action': 'CHECK_IN',
            'timestamp': datetime.now().strftime('%Y-%m-%d 08:00'),
            'status': 'ON_TIME',
            'liveScore': 97,
            'confidence': 0.99
        }
    ],
    
    'sample_overtime_requests': [
        {
            'employeeCode': 'EMP001',
            'requestDate': datetime.now().strftime('%Y-%m-%d'),
            'reason': 'Project deadline',
            'hoursRequested': 3,
            'status': 'PENDING',
            'requestType': 'OVERTIME'
        },
        {
            'employeeCode': 'EMP002',
            'requestDate': (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
            'reason': 'Bug fixing',
            'hoursRequested': 2,
            'status': 'APPROVED',
            'requestType': 'OVERTIME'
        }
    ]
}

class TestDataGenerator:
    """Generate and manage test data"""
    
    def __init__(self):
        self.data = TEST_DATA
    
    def generate_face_vector(self) -> str:
        """Generate a dummy face vector for testing"""
        # 128-dimensional vector (standard face embedding)
        vector = np.random.randn(128).astype(np.float32)
        vector_json = json.dumps(vector.tolist())
        vector_b64 = base64.b64encode(vector_json.encode()).decode()
        return vector_b64
    
    def show_test_data(self):
        """Display all test data"""
        from colorama import Fore, Style
        
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST DATA OVERVIEW")
        print(f"{'='*70}{Style.RESET_ALL}\n")
        
        print(f"{Fore.YELLOW}ADMIN USERS:{Style.RESET_ALL}")
        for admin in self.data['admin_users']:
            print(f"  - {admin['fullName']} ({admin['username']}/{admin['password']})")
            print(f"    Email: {admin['email']}")
            print(f"    Role: {admin['role']}")
        
        print(f"\n{Fore.YELLOW}EMPLOYEES:{Style.RESET_ALL}")
        for emp in self.data['employees']:
            print(f"  - {emp['fullName']} ({emp['employeeCode']})")
            print(f"    Email: {emp['email']}")
            print(f"    Department: {emp['department']}")
            print(f"    Position: {emp['position']}")
            print(f"    Password: {emp['password']}")
        
        print(f"\n{Fore.YELLOW}DEPARTMENTS:{Style.RESET_ALL}")
        for dept in self.data['departments']:
            print(f"  - {dept['name']} (Lead: {dept['lead']})")
        
        print(f"\n{Fore.YELLOW}SHIFTS:{Style.RESET_ALL}")
        for shift in self.data['shifts']:
            print(f"  - {shift['name']}: {shift['startTime']} - {shift['endTime']}")
        
        print(f"\n{Fore.YELLOW}SAMPLE ATTENDANCE:{Style.RESET_ALL}")
        for record in self.data['sample_attendance_records']:
            print(f"  - {record['employeeCode']} {record['action']} ({record['status']})")
            print(f"    Time: {record['timestamp']}, Confidence: {record['confidence']}")
        
        print(f"\n{Fore.YELLOW}SAMPLE OT REQUESTS:{Style.RESET_ALL}")
        for ot in self.data['sample_overtime_requests']:
            print(f"  - {ot['employeeCode']}: {ot['hoursRequested']}h ({ot['status']})")
            print(f"    Reason: {ot['reason']}")
        
        print(f"\n{'='*70}\n")
    
    def export_json(self, output_file: str = 'test_data.json'):
        """Export test data as JSON"""
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            print(f" Test data exported to {output_file}")
            return True
        except Exception as e:
            print(f" Error exporting test data: {e}")
            return False
    
    def export_csv(self, output_file: str = 'test_employees.csv'):
        """Export employee data as CSV"""
        import csv
        try:
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['employeeCode', 'fullName', 'email', 'department', 'position', 'password']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                for emp in self.data['employees']:
                    writer.writerow({k: emp.get(k, '') for k in fieldnames})
            print(f" Employee data exported to {output_file}")
            return True
        except Exception as e:
            print(f" Error exporting CSV: {e}")
            return False
    
    def get_login_credentials(self) -> dict:
        """Get login credentials for quick reference"""
        creds = {
            'admin': {
                'username': 'admin',
                'password': 'admin123',
                'email': 'admin@fac.local'
            },
            'employees': [
                {'code': emp['employeeCode'], 'password': emp['password']}
                for emp in self.data['employees']
            ]
        }
        return creds
    
    def print_sql_inserts(self):
        """Print SQL INSERT statements for manual database setup"""
        print(f"\n{Fore.CYAN}SQL INSERT STATEMENTS{Style.RESET_ALL}\n")
        
        # Admin users
        print("-- Insert Admin Users")
        for admin in self.data['admin_users']:
            print(f"INSERT INTO users (username, password, email, full_name, role) VALUES")
            print(f"  ('{admin['username']}', '{admin['password']}', '{admin['email']}', '{admin['fullName']}', '{admin['role']}');")
        
        # Employees
        print("\n-- Insert Employees")
        for emp in self.data['employees']:
            print(f"INSERT INTO employees (employee_code, full_name, email, department, position, join_date, salary, status) VALUES")
            print(f"  ('{emp['employeeCode']}', '{emp['fullName']}', '{emp['email']}', '{emp['department']}', '{emp['position']}', '{emp['joinDate']}', {emp['salary']}, '{emp['status']}');")
        
        # Departments
        print("\n-- Insert Departments")
        for dept in self.data['departments']:
            print(f"INSERT INTO departments (id, name, description, lead, budget, active) VALUES")
            print(f"  ({dept['id']}, '{dept['name']}', '{dept['description']}', '{dept['lead']}', {dept['budget']}, {1 if dept['active'] else 0});")
        
        # Shifts
        print("\n-- Insert Shifts")
        for shift in self.data['shifts']:
            print(f"INSERT INTO shifts (id, name, start_time, end_time, check_in_time, check_out_time) VALUES")
            print(f"  ({shift['id']}, '{shift['name']}', '{shift['startTime']}', '{shift['endTime']}', '{shift['checkInTime']}', '{shift['checkOutTime']}');")

def main():
    """Main entry point"""
    generator = TestDataGenerator()
    
    if len(sys.argv) < 2:
        generator.show_test_data()
        return
    
    action = sys.argv[1].lower()
    
    if action == 'show':
        generator.show_test_data()
    
    elif action == 'export':
        if len(sys.argv) > 2:
            format_type = sys.argv[2].lower()
            if format_type == 'json':
                generator.export_json()
            elif format_type == 'csv':
                generator.export_csv()
            else:
                print(f"Unknown format: {format_type}")
        else:
            generator.export_json()
    
    elif action == 'sql':
        generator.print_sql_inserts()
    
    elif action == 'credentials':
        import json
        creds = generator.get_login_credentials()
        print(json.dumps(creds, indent=2))
    
    elif action == 'face-vector':
        vector = generator.generate_face_vector()
        print(f"Sample Face Vector (Base64):")
        print(f"{vector}")
    
    else:
        print(f"Unknown action: {action}")
        print("Available actions: show, export, sql, credentials, face-vector")

if __name__ == "__main__":
    main()
