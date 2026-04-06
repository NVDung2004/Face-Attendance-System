"""Dialog package."""
from .auth_dialogs import AuthDialogs
from .admin_dialogs import AdminDialogs
from .employee_dialogs import EmployeeDialogs
# from .leave_dialogs import LeaveDialogs            
from .face_registration import FaceRegistrationDialog
# from .ot_dialogs import OtDialogs                   
from .manual_override_dialog import ManualOverrideDialog
from .delete_log_dialog import DeleteLogDialog
from .profile_dialog import ProfileDialog
# from .salary_diaglog import SalaryViewDialog      
# from .admin_payroll_dialog import AdminPayrollDialog  
# from .DepartmentDialog import DepartmentDialog
from .review_ot_dialog import show_review_ot_dialog
from .modern_datepicker import ModernDatePicker
from .user_status_dialog import UserStatusDialog
from .EmployeeOtRequestDialog import EmployeeOtRequestDialog
from .employee_ot_history_dialog import show_employee_ot_history_dialog
from .admin_attendance_summary_dialog import AdminAttendanceSummaryDialog
__all__ = [
    'AuthDialogs',
    'AdminDialogs',
    'EmployeeDialogs',
    # 'LeaveDialogs',                
    'FaceRegistrationDialog',
    # 'OtDialogs',                   
    'ManualOverrideDialog',
    'DeleteLogDialog',
    'ProfileDialog',
    'show_review_ot_dialog',
    'ModernDatePicker',
    'UserStatusDialog',
    'EmployeeOtRequestDialog',
    'show_employee_ot_history_dialog',
    'AdminAttendanceSummaryDialog',
    # 'SalaryViewDialog',           
    # 'AdminPayrollDialog',        
    # 'DepartmentDialog'
]