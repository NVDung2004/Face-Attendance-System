"""Dialog package."""

from .auth_dialogs import AuthDialogs
from .admin_dialogs import AdminDialogs
from .employee_dialogs import EmployeeDialogs
from .leave_dialogs import LeaveDialogs
from .face_registration import FaceRegistrationDialog
from .ot_dialogs import OtDialogs
from .manual_override_dialog import ManualOverrideDialog
from .delete_log_dialog import DeleteLogDialog
from .salary_diaglog import SalaryViewDialog
from .admin_payroll_dialog import AdminPayrollDialog
from .DepartmentDialog import DepartmentDialog   # nếu file viết hoa đúng như vậy

__all__ = [
    'AuthDialogs',
    'AdminDialogs',
    'EmployeeDialogs',
    'LeaveDialogs',
    'FaceRegistrationDialog',
    'OtDialogs',               # ← THIẾU DẤU PHẨY Ở ĐÂY
    'ManualOverrideDialog',
    'DeleteLogDialog',
    'SalaryViewDialog',
    'AdminPayrollDialog',
    'DepartmentDialog'
]
