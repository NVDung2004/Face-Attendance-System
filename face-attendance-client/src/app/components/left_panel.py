"""Modern Input Dialog & Left Panel - Clean UI with Grouped Functions"""

import customtkinter as ctk
from typing import Callable, Optional
import tkinter as tk
from tkinter import messagebox
import time

def _lp_debug(msg):
    try:
        ts = time.strftime('%H:%M:%S')
        print(f"[LeftPanel DEBUG] {ts} - {msg}")
    except Exception:
        print(f"[LeftPanel DEBUG] {msg}")


class ModernInputDialog(ctk.CTkToplevel):
    """Modern Input Dialog with Enter key support"""
    
    def __init__(self, parent, title, text, colors):
        super().__init__(parent)
        self.output = None
        self.colors = colors
        
        self.title(title)
        self.geometry("440x280")
        self.resizable(False, False)
        
        bg_dark = colors.get('bg_dark', '#1a1d23')
        bg_card = colors.get('bg_card', '#252a34')
        accent_blue = colors.get('accent_blue', '#3b82f6')
        accent_green = colors.get('btn_primary_bg', '#22c55e')
        text_primary = colors.get('text_primary', '#f1f5f9')
        text_secondary = colors.get('text_secondary', '#94a3b8')
        border = colors.get('border', '#334155')
        
        self.configure(fg_color=bg_dark)
        self.transient(parent)
        self.grab_set()
        
        self.update_idletasks()
        try:
            x = (self.winfo_screenwidth() - 440) // 2
            y = (self.winfo_screenheight() - 280) // 2
            self.geometry(f"+{x}+{y}")
        except: pass

        ctk.CTkFrame(self, fg_color=accent_blue, height=3, corner_radius=0).pack(fill="x")
        
        ctk.CTkLabel(self, text=title.upper(), font=("Segoe UI", 18, "bold"), 
                    text_color=text_primary).pack(pady=(28, 8))
        
        ctk.CTkLabel(self, text=text, font=("Segoe UI", 13), 
                    text_color=text_secondary).pack(pady=(0, 20))
        
        self.entry = ctk.CTkEntry(self, width=320, height=46, font=("Segoe UI", 14),
                                 fg_color=bg_card,
                                 border_color=border, border_width=1,
                                 text_color=text_primary,
                                 placeholder_text="Type here...",
                                 placeholder_text_color="#64748b",
                                 corner_radius=8)
        self.entry.pack(pady=8)
        self.entry.focus()
        
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=55, pady=28)
        
        ctk.CTkButton(btn_frame, text="Cancel", width=120, height=42,
                     fg_color=bg_card, 
                     border_width=1, border_color=border, 
                     hover_color="#374151",
                     text_color=text_secondary, font=("Segoe UI", 12),
                     corner_radius=8,
                     command=self.destroy).pack(side="left")
        
        ctk.CTkButton(btn_frame, text="Confirm", width=140, height=42,
                     fg_color=accent_green, hover_color="#16a34a",
                     text_color="#ffffff", font=("Segoe UI", 13, "bold"),
                     corner_radius=8,
                     command=self.on_ok).pack(side="right")
        
        self.entry.bind('<Return>', lambda e: self.on_ok())
        self.bind('<Escape>', lambda e: self.destroy())
        
        self.wait_window()

    def on_ok(self):
        self.output = self.entry.get()
        self.destroy()

    def get_input(self):
        return self.output


class LeftPanelComponent:
    """Dynamic Sidebar with Scrollable Grouped Functions"""

    def __init__(self, parent, colors, main_app):
        self.colors = colors
        self.main_app = main_app
        self.admin_api = None
        self.section_states = {}
        
        self.bg_color = colors.get('bg_card', '#1e2430')
        self.bg_dark = colors.get('bg_dark', '#151922')
        self.bg_section = '#252d3a'
        self.accent_blue = colors.get('accent_blue', '#3b82f6')
        self.accent_green = colors.get('accent_green', '#22c55e')
        self.accent_red = colors.get('accent_red', '#ef4444')
        self.accent_orange = '#f59e0b'
        self.accent_purple = '#a855f7'
        self.accent_cyan = '#06b6d4'
        self.text_primary = colors.get('text_primary', '#f1f5f9')
        self.text_secondary = colors.get('text_secondary', '#94a3b8')
        self.border = colors.get('border', '#334155')
        
        self.setup_panel(parent)
        self.update_ui_state()

    def setup_panel(self, parent):
        """Setup scrollable layout structure"""
        self.container = ctk.CTkFrame(parent, fg_color="transparent", width=300)
        self.container.pack(fill="y", side="left")
        self.container.pack_propagate(False)

        self.main_frame = ctk.CTkScrollableFrame(
            self.container,
            fg_color=self.bg_color,
            corner_radius=0,
            width=300,
            scrollbar_button_color=self.accent_blue,
            scrollbar_button_hover_color=self.lighten_color(self.accent_blue),
        )
        self.main_frame.pack(fill="both", side="top", expand=True)
        self.main_frame.grid_columnconfigure(0, weight=1)

        self.footer_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self.footer_frame.pack(fill="x", side="bottom", padx=8, pady=8)

        self.camera_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.login_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.employee_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.admin_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        
        self.setup_camera_section()
        self.setup_login_section()
        self.setup_employee_section()
        self.setup_admin_section()
        
        self.logout_btn = self.create_action_button(
            self.footer_frame, "Sign Out", self.handle_logout, 
            color=self.accent_red, icon="[X]"
        )

    def update_ui_state(self):
        """Switch UI context based on login status"""
        try:
            if getattr(self, 'adv_expanded', False):
                self.adv_content.pack_forget()
                self.adv_toggle_btn.configure(text="Show Options")
                self.adv_expanded = False
        except: pass

        self.camera_frame.pack(fill="x", pady=(10, 5))
        
        self.login_frame.pack_forget()
        self.employee_frame.pack_forget()
        self.admin_frame.pack_forget()
        self.logout_btn.pack_forget()
        
        self.main_frame.update_idletasks()
        
        if self.main_app.admin_logged_in:
            self.admin_frame.pack(fill="x", pady=5)
            self.logout_btn.pack(fill="x", padx=12, pady=(15, 20))
            
            self.main_app.root.after(50, lambda: self._scroll_to_top())
            self.main_app.root.after(150, lambda: self._ensure_footer_visible())
            
        elif self.main_app.employee_logged_in:
            self.employee_frame.pack(fill="x", pady=5)
            self.logout_btn.pack(fill="x", padx=12, pady=(15, 20))
            
            self.main_app.root.after(50, lambda: self._scroll_to_top())
            self.main_app.root.after(150, lambda: self._ensure_footer_visible())
            
        else:
            self.login_frame.pack(fill="x", pady=5)
            self.main_app.root.after(50, lambda: self._scroll_to_top())

    def setup_camera_section(self):
        self.camera_frame.pack(fill="x", pady=(10, 5))
        
        card = self.create_section_card(self.camera_frame, "CAMERA", self.accent_cyan)
        
        select_frame = ctk.CTkFrame(card, fg_color="transparent")
        select_frame.pack(fill="x", padx=12, pady=(8, 5))
        
        ctk.CTkLabel(select_frame, text="Source", font=("Segoe UI", 11), 
                    text_color=self.text_secondary).pack(side="left")
        
        self.camera_selector = ctk.CTkComboBox(
            select_frame,
            values=["Camera 0", "Camera 1", "Camera 2"],
            command=self.on_camera_changed,
            width=160, height=32,
            fg_color=self.bg_dark,
            border_color=self.border,
            button_color=self.accent_blue,
            dropdown_fg_color=self.bg_section,
            dropdown_hover_color="#374151",
            font=("Segoe UI", 11),
            corner_radius=6
        )
        self.camera_selector.pack(side="right")
        self.camera_selector.set("Camera 0")
        
        self.start_btn = ctk.CTkButton(
            card, text="START ATTENDANCE", command=self.main_app.start_attendance_mode,
            fg_color=self.accent_green, hover_color="#16a34a",
            height=40, font=("Segoe UI", 12, "bold"),
            corner_radius=8, text_color="#ffffff"
        )
        self.start_btn.pack(fill="x", padx=12, pady=(10, 5))
        
        self.create_button(card, "Test Camera", self.main_app.test_camera).pack(fill="x", padx=12, pady=(0, 12))

    def on_camera_changed(self, choice):
        idx = int(choice.split()[-1])
        self.main_app.camera_manager.selected_camera = idx
        if self.main_app.camera_manager.camera_running:
            self.main_app.stop_camera()
            self.main_app.root.after(500, self.main_app.start_attendance_mode)

    def setup_login_section(self):
        card = self.create_section_card(self.login_frame, "LOGIN", self.accent_blue)
        
        self.create_button(card, "Employee Login", self.main_app.employee_login, 
                          icon="[E]").pack(fill="x", padx=12, pady=4)
        self.create_button(card, "Admin Login", self.main_app.admin_login, 
                          icon="[A]").pack(fill="x", padx=12, pady=(4, 12))

    def setup_employee_section(self):
        card = self.create_section_card(self.employee_frame, "MY DASHBOARD", self.accent_green)
        
        self.create_button(card, "My Profile", self.main_app.view_my_profile, 
                          icon="[P]").pack(fill="x", padx=12, pady=4)
        self.create_button(card, "Request OT", self.show_employee_ot_request_dialog, 
                          icon="[+]").pack(fill="x", padx=12, pady=4)
        self.create_button(card, "OT History", self.main_app.view_employee_ot_history, 
                          icon="[H]").pack(fill="x", padx=12, pady=4)
        self.create_button(card, "Change Password", self.main_app.employee_change_password, 
                          icon="[*]").pack(fill="x", padx=12, pady=(4, 12))

    def setup_admin_section(self):
        reg_card = self.create_section_card(self.admin_frame, "REGISTRATION", self.accent_blue)
        self.create_button(reg_card, "Register New User", self.main_app.register_new_user, 
                          icon="[+]").pack(fill="x", padx=12, pady=4)
        self.create_button(reg_card, "Register Face ID", self.show_register_face_dialog, 
                          icon="[F]").pack(fill="x", padx=12, pady=4)
        self.create_button(reg_card, "Check Face Status", self.show_user_status_dialog, 
                          icon="[?]").pack(fill="x", padx=12, pady=(4, 12))
        
        report_card = self.create_section_card(self.admin_frame, "REPORTS", self.accent_green)
        self.create_button(report_card, "Attendance Summary", self.show_admin_attendance_summary_dialog, 
                          icon="[S]").pack(fill="x", padx=12, pady=4)
        self.create_button(report_card, "Set Shift Time", self.main_app.set_shift_time, 
                          icon="[T]").pack(fill="x", padx=12, pady=(4, 12))
        
        ot_card = self.create_section_card(self.admin_frame, "OT MANAGEMENT", self.accent_orange)
        self.create_button(ot_card, "Review OT Today", self.main_app.review_ot_today, 
                          icon="[R]").pack(fill="x", padx=12, pady=4)
        self.create_button(ot_card, "Manual Override", self.main_app.manual_override_attendance, 
                          icon="[M]").pack(fill="x", padx=12, pady=(4, 12))
        
        pwd_card = self.create_section_card(self.admin_frame, "PASSWORD", self.accent_purple)
        self.create_button(pwd_card, "Reset Employee Password", self.show_admin_reset_password_dialog, 
                          icon="[R]").pack(fill="x", padx=12, pady=4)
        self.create_button(pwd_card, "Change My Password", self.show_admin_change_own_password_dialog, 
                          icon="[C]").pack(fill="x", padx=12, pady=(4, 12))
        
        adv_card = self.create_section_card(self.admin_frame, "ADVANCED", self.accent_red)
        self.adv_content = ctk.CTkFrame(adv_card, fg_color="transparent")
        
        self.create_button(self.adv_content, "View All Employees", self.show_view_all_employees_dialog, 
                          icon="[👥]").pack(fill="x", pady=4)
        self.create_button(self.adv_content, "Update User", self.show_update_user_dialog, 
                          icon="[✎]").pack(fill="x", pady=4)
        self.create_button(self.adv_content, "Disable User", self.show_disable_user_dialog, 
                          icon="[X]").pack(fill="x", pady=4)
        self.create_button(self.adv_content, "Delete Log", self.main_app.delete_attendance_log, 
                          icon="[D]").pack(fill="x", pady=4)
        self.create_button(self.adv_content, "Reset All Data", self.main_app.reset_all_attendance, 
                          icon="[!]").pack(fill="x", pady=4)
        self.create_button(self.adv_content, "Admin Password", self.main_app.admin_change_password, 
                          icon="[A]").pack(fill="x", pady=4)
        
        self.adv_toggle_btn = ctk.CTkButton(
            adv_card, text="Show Options", 
            command=self.toggle_advanced,
            fg_color="transparent", border_width=1, border_color=self.border,
            hover_color=self.bg_dark, text_color=self.text_secondary,
            height=36, corner_radius=6, font=("Segoe UI", 11)
        )
        self.adv_toggle_btn.pack(fill="x", padx=12, pady=(4, 12))
        self.adv_expanded = False

    def toggle_advanced(self):
        if self.adv_expanded:
            self.adv_content.pack_forget()
            self.adv_toggle_btn.configure(text="Show Options")
            self.adv_expanded = False
        else:
            self.adv_content.pack(fill="x", padx=12, pady=(0, 8))
            self.adv_toggle_btn.configure(text="Hide Options")
            self.adv_expanded = True

    def create_section_card(self, parent, title, accent_color):
        """Create a section card with header"""
        card = ctk.CTkFrame(parent, fg_color=self.bg_section, corner_radius=10)
        card.pack(fill="x", padx=10, pady=6)
        
        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=12, pady=(12, 8))
        
        ctk.CTkFrame(header, width=4, height=16, fg_color=accent_color, 
                    corner_radius=2).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(header, text=title, font=("Segoe UI", 11, "bold"), 
                    text_color=self.text_primary).pack(side="left")
        
        return card

    def create_button(self, parent, text, command, icon=None):
        """Create standard button"""
        display_text = f"{icon}  {text}" if icon else text
        return ctk.CTkButton(
            parent, text=display_text, command=command,
            fg_color="transparent", border_width=1, border_color=self.border,
            hover_color=self.bg_dark, text_color=self.text_primary,
            height=38, corner_radius=6, font=("Segoe UI", 11),
            anchor="w"
        )

    def create_action_button(self, parent, text, command, color, icon=None):
        """Create colored action button"""
        display_text = f"{icon}  {text}" if icon else text
        return ctk.CTkButton(
            parent, text=display_text, command=command,
            fg_color=color, hover_color=self.darken_color(color),
            text_color="#ffffff", height=42, corner_radius=8,
            font=("Segoe UI", 12, "bold")
        )

    def darken_color(self, hex_color, factor=0.8):
        try:
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return f'#{int(r*factor):02x}{int(g*factor):02x}{int(b*factor):02x}'
        except: 
            return hex_color

    def lighten_color(self, hex_color, factor=1.2):
        try:
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return f'#{min(int(r*factor), 255):02x}{min(int(g*factor), 255):02x}{min(int(b*factor), 255):02x}'
        except: 
            return hex_color

    def _scroll_to_top(self):
        """Scroll to top with multiple fallback methods"""
        try:
            self.main_frame.update_idletasks()
            
            if hasattr(self.main_frame, 'yview_moveto'):
                self.main_frame.yview_moveto(0)
            elif hasattr(self.main_frame, '_canvas'):
                self.main_frame._canvas.yview_moveto(0)
            elif hasattr(self.main_frame, 'canvas'):
                self.main_frame.canvas.yview_moveto(0)
            else:
                children = self.main_frame.winfo_children()
                if children:
                    children[0].focus_set()
        except: pass

    def _ensure_footer_visible(self):
        """Ensure footer is visible with proper repack"""
        try:
            self.container.update_idletasks()
            self.footer_frame.tkraise()
            
            try:
                f_y = self.footer_frame.winfo_rooty()
                c_y = self.container.winfo_rooty()
                c_h = self.container.winfo_height()
                
                if f_y < c_y or f_y > (c_y + c_h):
                    self.footer_frame.pack_forget()
                    self.container.update_idletasks()
                    self.footer_frame.pack(fill="x", side="bottom", padx=8, pady=8)
            except: pass
        except: pass

    def handle_logout(self):
        """Fixed logout handler"""
        if messagebox.askyesno("Logout", "Are you sure you want to sign out?"):
            try:
                self.main_app.api_client.logout()
            except: pass

            self.main_app.admin_logged_in = False
            self.main_app.employee_logged_in = False
            
            try:
                if self.adv_expanded:
                    self.adv_content.pack_forget()
                    self.adv_expanded = False
            except: pass

            self.main_app.update_login_status()
            
            try:
                self.main_app.user_info_panel.reset_user_info()
            except: pass

            self.main_app.root.after(20, lambda: self.update_ui_state())
            
            self.main_app.root.after(150, lambda: messagebox.showinfo("Logout", "Signed out successfully"))

    def show_admin_attendance_summary_dialog(self):
        from app.dialogs.admin_attendance_summary_dialog import show_admin_attendance_summary_dialog
        parent = getattr(self.main_app, 'root', self.main_app)
        show_admin_attendance_summary_dialog(parent, self.admin_api or self.main_app.api_client, self.colors)

    def show_employee_ot_request_dialog(self):
        from app.dialogs.EmployeeOtRequestDialog import EmployeeOtRequestDialog 
        EmployeeOtRequestDialog(
            parent=self.main_app.root,
            api_client=self.main_app.api_client,
            colors=self.colors
        )        

    def show_user_status_dialog(self):
        from app.dialogs.user_status_dialog import UserStatusDialog
        UserStatusDialog(
            parent=self.main_app.root,
            admin_api=self.main_app.api_client,
            colors=self.colors
        )

    def show_register_face_dialog(self):
        was_running = False
        if self.main_app.camera_manager.camera_running:
            self.main_app.stop_camera()
            was_running = True

        dialog = ModernInputDialog(
            parent=self.main_app.root,
            title="Register Face",
            text="Enter Employee Code to begin:",
            colors=self.colors
        )
        
        code = dialog.get_input()
        
        if code and code.strip():
            self.main_app.register_face(code.strip())
        else:
            if was_running:
                self.main_app.root.after(500, self.main_app.start_attendance_mode)

    def set_admin_api(self, admin_api):
        self.admin_api = admin_api

    def show_admin_reset_password_dialog(self):
        if hasattr(self.main_app, 'admin_dialogs'):
            self.main_app.admin_dialogs.admin_reset_employee_password()
        else:
            messagebox.showerror("Error", "Admin dialogs not available.")

    def show_admin_change_own_password_dialog(self):
        if hasattr(self.main_app, 'admin_dialogs'):
            self.main_app.admin_dialogs.admin_change_own_password()
        else:
            messagebox.showerror("Error", "Admin dialogs not available.")

    def show_update_user_dialog(self):
        users_list = self.main_app.api_client.get_users_status()
        if not users_list:
            messagebox.showerror("Error", "Could not load users list")
            return
        
        from app.dialogs.update_user_dialog import UpdateUserDialog
        UpdateUserDialog(
            parent=self.main_app.root,
            api_client=self.main_app.api_client,
            colors=self.colors,
            users_list=users_list
        )

    def show_disable_user_dialog(self):
        users_list = self.main_app.api_client.get_users_status()
        if not users_list:
            messagebox.showerror("Error", "Could not load users list")
            return
        
        from app.dialogs.disable_user_dialog import DisableUserDialog
        DisableUserDialog(
            parent=self.main_app.root,
            api_client=self.main_app.api_client,
            colors=self.colors,
            users_list=users_list
        )

    def show_view_all_employees_dialog(self):
        from app.dialogs.view_all_employees_dialog import ViewAllEmployeesDialog
        ViewAllEmployeesDialog(
            parent=self.main_app.root,
            api_client=self.main_app.api_client,
            colors=self.colors
        )
