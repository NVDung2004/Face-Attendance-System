"""Dialog package."""

from .auth_dialogs import AuthDialogs
from .admin_dialogs import AdminDialogs
from .employee_dialogs import EmployeeDialogs
from .leave_dialogs import LeaveDialogs
from .face_registration import FaceRegistrationDialog
from .ot_dialogs import OtDialogs
from .manual_override_dialog import ManualOverrideDialog
from .delete_log_dialog import DeleteLogDialog
__all__ = [
    'AuthDialogs',
    'AdminDialogs', 
    'EmployeeDialogs',
    'LeaveDialogs',
    'FaceRegistrationDialog',
    "OtDialogs"
    "ManualOverrideDialog",
    "DeleteLogDialog"
]