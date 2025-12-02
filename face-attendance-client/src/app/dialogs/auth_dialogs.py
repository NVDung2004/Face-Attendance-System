"""Authentication dialogs for login/logout functionality."""

import tkinter as tk
from tkinter import messagebox
from .base_dialog import BaseDialog

class AuthDialogs:
    """Authentication dialog handlers"""
    
    def __init__(self, main_app):
        self.main_app = main_app
        self.colors = main_app.colors
    
    def employee_login(self):
        """Employee login dialog"""
        dialog = BaseDialog(
            self.main_app.root, 
            "Employee Login", 
            "400x320", 
            self.colors['accent_green'], 
            self.colors
        )
        
        code_entry = dialog.create_input_field(dialog.content, "Employee Code")
        code_entry.focus()
        pass_entry = dialog.create_input_field(dialog.content, "Password", show="•")
        
        def do_login(event=None):
            code = code_entry.get()
            password = pass_entry.get()
            
            if not code or not password:
                dialog.show_warning("Please fill all fields!")
                return
            
            if self.main_app.api_client.login_employee(code, password):
                self.main_app.employee_logged_in = True
                self.main_app.update_login_status()
                dialog.show_info(f"Welcome, {self.main_app.api_client.full_name}!")
                dialog.close()
            else:
                dialog.show_error("Login failed")
        
        # Key bindings
        code_entry.bind('<Return>', lambda e: pass_entry.focus())
        pass_entry.bind('<Return>', do_login)
        dialog.dialog.bind('<Return>', do_login)
                
        dialog.create_buttons("Login", do_login, self.colors['accent_green'])
        
    def admin_login(self):
        """Admin login dialog"""
        dialog = BaseDialog(
            self.main_app.root,
            "Admin Login", 
            "400x320", 
            self.colors['accent_red'], 
            self.colors
        )
        
        id_entry = dialog.create_input_field(dialog.content, "Admin ID")
        id_entry.focus()
        pass_entry = dialog.create_input_field(dialog.content, "Password", show="•")
        
        def do_login(event=None):
            admin_id = id_entry.get()
            pwd = pass_entry.get()
            
            if not admin_id or not pwd:
                dialog.show_warning("Please fill all fields!")
                return
            
            if self.main_app.api_client.login_admin(admin_id, pwd):
                self.main_app.admin_logged_in = True
                self.main_app.update_login_status()
                dialog.show_info("Admin logged in successfully!")
                dialog.close()
            else:
                dialog.show_error("Login failed")
        
        # Key bindings
        id_entry.bind('<Return>', lambda e: pass_entry.focus())
        pass_entry.bind('<Return>', do_login)
        dialog.dialog.bind('<Return>', do_login)
                
        dialog.create_buttons("Login", do_login, self.colors['accent_red'])
    
    def logout(self):
        """Logout functionality"""
        if (self.main_app.admin_logged_in or 
            self.main_app.employee_logged_in or 
            self.main_app.api_client.access_token):
            
            self.main_app.api_client.logout()
            self.main_app.admin_logged_in = False
            self.main_app.employee_logged_in = False
            self.main_app.update_login_status()
            self.main_app.user_info_panel.reset_user_info()
            messagebox.showinfo("Logout", "Logged out successfully")
        else:
            messagebox.showinfo("Info", "Not logged in")