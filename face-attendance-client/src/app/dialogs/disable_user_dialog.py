"""Dialog for disabling users"""

import customtkinter as ctk
from tkinter import messagebox
import tkinter as tk


class DisableUserDialog(ctk.CTkToplevel):
    """Dialog for Admin to disable/deactivate/enable/delete users"""
    
    def __init__(self, parent, api_client, colors, users_list):
        super().__init__(parent)
        self.api_client = api_client
        self.colors = colors
        self.users_list = users_list
        self.selected_user = None
        
        self.title("User Management")
        self.geometry("600x550")
        self.resizable(False, False)
        
        # Colors
        self.bg_dark = colors.get('bg_dark', '#1a1d23')
        self.bg_card = colors.get('bg_card', '#252a34')
        self.accent_red = colors.get('accent_red', '#ef4444')
        self.accent_green = colors.get('accent_green', '#10b981')
        self.accent_blue = colors.get('accent_blue', '#3b82f6')
        self.accent_yellow = colors.get('accent_yellow', '#f59e0b')
        self.text_primary = colors.get('text_primary', '#f1f5f9')
        self.text_secondary = colors.get('text_secondary', '#94a3b8')
        self.border = colors.get('border', '#334155')
        
        self.configure(fg_color=self.bg_dark)
        self.transient(parent)
        self.grab_set()
        
        # Center window
        self.update_idletasks()
        try:
            x = (self.winfo_screenwidth() - 600) // 2
            y = (self.winfo_screenheight() - 550) // 2
            self.geometry(f"+{x}+{y}")
        except: pass
        
        self.setup_ui()

    def setup_ui(self):
        """Setup dialog UI"""
        # Header
        ctk.CTkFrame(self, fg_color=self.accent_blue, height=3).pack(fill="x")
        
        ctk.CTkLabel(self, text="USER MANAGEMENT", font=("Segoe UI", 18, "bold"),
                    text_color=self.text_primary).pack(pady=(20, 10))
        
        ctk.CTkLabel(self, text="Enable, disable, or delete user accounts",
                    font=("Segoe UI", 12), text_color=self.text_secondary).pack()
        
        # User selection frame
        select_frame = ctk.CTkFrame(self, fg_color="transparent")
        select_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(select_frame, text="Select User:", font=("Segoe UI", 11),
                    text_color=self.text_primary).pack(anchor="w")
        
        self.user_display_list = [f"{u.get('fullName', 'N/A')} ({u.get('employeeCode', 'N/A')})" 
                                  for u in self.users_list]
        
        self.user_combo = ctk.CTkComboBox(
            select_frame,
            values=self.user_display_list,
            command=self.on_user_selected,
            width=500, height=40,
            fg_color=self.bg_card,
            border_color=self.border,
            button_color=self.accent_blue,
            dropdown_fg_color=self.bg_card,
            font=("Segoe UI", 11),
            corner_radius=6
        )
        self.user_combo.pack(pady=(8, 20))
        
        # Info display frame
        info_frame = ctk.CTkFrame(select_frame, fg_color=self.bg_card, corner_radius=8)
        info_frame.pack(fill="both", expand=True, pady=10)
        
        self.info_label = ctk.CTkLabel(
            info_frame,
            text="No user selected",
            font=("Segoe UI", 10),
            text_color=self.text_secondary,
            justify="left"
        )
        self.info_label.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Button frame (3 columns)
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        # Left buttons
        left_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        left_frame.pack(side="left", fill="x", expand=True)
        
        ctk.CTkButton(left_frame, text="Cancel", width=100, height=42,
                     fg_color=self.bg_card, border_width=1, border_color=self.border,
                     hover_color="#374151", text_color=self.text_secondary,
                     font=("Segoe UI", 11), corner_radius=8,
                     command=self.destroy).pack(side="left", padx=(0, 5))
        
        # Middle button (Enable)
        ctk.CTkButton(left_frame, text="Enable", width=100, height=42,
                     fg_color=self.accent_green, hover_color="#059669",
                     text_color="#ffffff", font=("Segoe UI", 11, "bold"),
                     corner_radius=8, command=self.enable_user).pack(side="left", padx=5)
        
        # Right frame
        right_frame = ctk.CTkFrame(btn_frame, fg_color="transparent")
        right_frame.pack(side="right", fill="x")
        
        # Delete button (red)
        ctk.CTkButton(right_frame, text="🗑️ Delete", width=100, height=42,
                     fg_color=self.accent_red, hover_color="#dc2626",
                     text_color="#ffffff", font=("Segoe UI", 11, "bold"),
                     corner_radius=8, command=self.delete_user).pack(side="left", padx=(0, 5))
        
        # Disable button
        ctk.CTkButton(right_frame, text="Disable", width=100, height=42,
                     fg_color=self.accent_red, hover_color="#dc2626",
                     text_color="#ffffff", font=("Segoe UI", 11, "bold"),
                     corner_radius=8, command=self.disable_user).pack(side="left")
        
        # Bind Enter key
        self.bind('<Return>', lambda e: self.disable_user())

    def on_user_selected(self, choice):
        """Handle user selection"""
        try:
            # Tìm index của selected value trong display list
            idx = self.user_display_list.index(choice)
            if idx >= 0 and idx < len(self.users_list):
                self.selected_user = self.users_list[idx]
                self.update_info_display()
        except ValueError:
            self.selected_user = None
            self.update_info_display()

    def update_info_display(self):
        """Update info display with selected user details"""
        if not self.selected_user:
            self.info_label.configure(text="No user selected")
            return
        
        status = self.selected_user.get('status', 'N/A')
        status_color = "🟢 ACTIVATED" if status == "ACTIVATED" else "🔴 BANNED"
        
        info_text = (
            f"Employee Code: {self.selected_user.get('employeeCode', 'N/A')}\n"
            f"Full Name: {self.selected_user.get('fullName', 'N/A')}\n"
            f"Email: {self.selected_user.get('email', 'N/A')}\n"
            f"Position: {self.selected_user.get('positionName', 'N/A')}\n"
            f"Status: {status_color}"
        )
        self.info_label.configure(text=info_text)

    def disable_user(self):
        """Disable user account"""
        if not self.selected_user:
            messagebox.showerror("Error", "Please select a user first")
            return
        
        if self.selected_user.get('status') == 'BANNED':
            messagebox.showwarning("Warning", "This user is already disabled")
            return
        
        # Double confirmation
        confirm = messagebox.askyesno(
            "Confirm Disable",
            f"Are you sure you want to disable this user?\n\n"
            f"Name: {self.selected_user.get('fullName')}\n"
            f"Employee Code: {self.selected_user.get('employeeCode')}\n\n"
            f"They will not be able to log in anymore."
        )
        
        if not confirm:
            return
        
        # Call API
        result = self.api_client.disable_user(self.selected_user.get("userId"))
        
        if isinstance(result, dict) and "error" not in result.get("message", "").lower():
            messagebox.showinfo("Success",
                              f"User disabled successfully!\n\n"
                              f"Employee: {result.get('employeeCode')}\n"
                              f"Status: {result.get('status')}")
            self.destroy()
        else:
            error_msg = result.get("message") or result.get("error") if isinstance(result, dict) else str(result)
            messagebox.showerror("Error", f"Failed to disable user:\n\n{error_msg}")

    def enable_user(self):
        """Re-enable/reactivate user account"""
        if not self.selected_user:
            messagebox.showerror("Error", "Please select a user first")
            return
        
        if self.selected_user.get('status') == 'ACTIVATED':
            messagebox.showwarning("Warning", "This user is already enabled")
            return
        
        # Confirmation
        confirm = messagebox.askyesno(
            "Confirm Enable",
            f"Are you sure you want to enable this user?\n\n"
            f"Name: {self.selected_user.get('fullName')}\n"
            f"Employee Code: {self.selected_user.get('employeeCode')}\n\n"
            f"They will be able to log in again."
        )
        
        if not confirm:
            return
        
        # Call API
        result = self.api_client.enable_user(self.selected_user.get("userId"))
        
        if isinstance(result, dict) and "error" not in result.get("message", "").lower():
            messagebox.showinfo("Success",
                              f"User enabled successfully!\n\n"
                              f"Employee: {result.get('employeeCode')}\n"
                              f"Status: {result.get('status')}")
            self.destroy()
        else:
            error_msg = result.get("message") or result.get("error") if isinstance(result, dict) else str(result)
            messagebox.showerror("Error", f"Failed to enable user:\n\n{error_msg}")

    def delete_user(self):
        """Delete user permanently"""
        if not self.selected_user:
            messagebox.showerror("Error", "Please select a user first")
            return
        
        # Double confirmation
        confirm1 = messagebox.askyesno(
            "Confirm Delete",
            f"  This will PERMANENTLY DELETE this user!\n\n"
            f"Name: {self.selected_user.get('fullName')}\n"
            f"Employee Code: {self.selected_user.get('employeeCode')}\n\n"
            f"This action CANNOT be undone!"
        )
        
        if not confirm1:
            return
        
        # Second confirmation
        confirm2 = messagebox.askyesno(
            "Final Confirmation",
            f"[WARNING] Are you absolutely sure?\n\n"
            f"Employee: {self.selected_user.get('fullName')}\n"
            f"Code: {self.selected_user.get('employeeCode')}\n\n"
            f"Type YES to confirm permanent deletion."
        )
        
        if not confirm2:
            return
        
        # Call API
        result = self.api_client.delete_user(self.selected_user.get("userId"))
        
        if isinstance(result, dict) and "error" not in result.get("message", "").lower():
            messagebox.showinfo("Success",
                              f"User deleted permanently!\n\n"
                              f"Employee Code: {result.get('employeeCode')}")
            self.destroy()
        else:
            error_msg = result.get("message") or result.get("error") if isinstance(result, dict) else str(result)
            messagebox.showerror("Error", f"Failed to delete user:\n\n{error_msg}")
