"""Dialog for updating user information"""

import customtkinter as ctk
from tkinter import messagebox
from typing import Dict, Any, List


class UpdateUserDialog(ctk.CTkToplevel):
    """Dialog for Admin to update user information"""
    
    def __init__(self, parent, api_client, colors, users_list):
        super().__init__(parent)
        self.api_client = api_client
        self.colors = colors
        self.users_list = users_list
        self.selected_user = None
        
        # Load dropdown data
        self.departments = []
        self.positions = []
        self.dept_map = {}  # dept_name -> dept_id
        self.pos_map = {}   # pos_name -> pos_id
        self.load_dropdown_data()
        
        self.title("Update User Information")
        self.geometry("600x700")
        self.resizable(False, False)
        
        # Colors
        self.bg_dark = colors.get('bg_dark', '#1a1d23')
        self.bg_card = colors.get('bg_card', '#252a34')
        self.accent_blue = colors.get('accent_blue', '#3b82f6')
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
            y = (self.winfo_screenheight() - 700) // 2
            self.geometry(f"+{x}+{y}")
        except: pass
        
        self.setup_ui()

    def load_dropdown_data(self):
        """Load departments, positions from API"""
        try:
            self.departments = self.api_client.get_all_departments()
            self.positions = self.api_client.get_all_positions()
            
            # Build maps for quick lookup
            for dept in self.departments:
                self.dept_map[dept.get('name', '')] = dept.get('id')
            for pos in self.positions:
                self.pos_map[pos.get('name', '')] = pos.get('id')
            
            print(f" Loaded {len(self.departments)} departments and {len(self.positions)} positions")
        except Exception as e:
            print(f" Error loading dropdown data: {e}")

    def setup_ui(self):
        """Setup dialog UI"""
        # Header
        ctk.CTkFrame(self, fg_color=self.accent_blue, height=3).pack(fill="x")
        
        ctk.CTkLabel(self, text="UPDATE USER", font=("Segoe UI", 18, "bold"),
                    text_color=self.text_primary).pack(pady=(20, 10))
        
        ctk.CTkLabel(self, text="Select user to update their information",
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
        self.user_combo.pack(pady=(8, 0))
        
        # Scrollable frame for form fields
        scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color=self.accent_blue
        )
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Enable mouse wheel scrolling on scrollable frame
        def _on_mousewheel(event):
            scroll_frame._parent_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        scroll_frame.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Main content frame
        content_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        content_frame.pack(fill="both", expand=True)
        
        # Fields that will be populated dynamically
        self.fields = {}
        
        # Create input fields for text inputs
        for field_label, field_key in [
            ("Full Name", "fullName"),
            ("Email", "email"),
            ("Phone Number", "phoneNumber"),
        ]:
            self.create_input_field(content_frame, field_label, field_key)
        
        # Create dropdown fields
        dept_names = [d.get('name', '') for d in self.departments] if self.departments else []
        pos_names = [p.get('name', '') for p in self.positions] if self.positions else []
        job_levels = ["Intern", "Fresher", "Junior", "Middle", "Senior"]
        
        self.create_dropdown_field(content_frame, "Department", "departmentName", dept_names)
        self.create_dropdown_field(content_frame, "Position", "positionName", pos_names)
        self.create_dropdown_field(content_frame, "Job Level", "levelName", job_levels)
        
        # Button frame
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(btn_frame, text="Cancel", width=140, height=42,
                     fg_color=self.bg_card, border_width=1, border_color=self.border,
                     hover_color="#374151", text_color=self.text_secondary,
                     font=("Segoe UI", 12), corner_radius=8,
                     command=self.destroy).pack(side="left", padx=(0, 10))
        
        ctk.CTkButton(btn_frame, text="Update User", width=160, height=42,
                     fg_color=self.accent_blue, hover_color="#2563eb",
                     text_color="#ffffff", font=("Segoe UI", 13, "bold"),
                     corner_radius=8, command=self.update_user).pack(side="right")
        
        # Bind Enter key to update
        self.bind('<Return>', lambda e: self.update_user())

    def create_input_field(self, parent, label, key):
        """Create a labeled input field"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(frame, text=label, font=("Segoe UI", 11),
                    text_color=self.text_primary).pack(anchor="w")
        
        entry = ctk.CTkEntry(
            frame, height=40, font=("Segoe UI", 11),
            fg_color=self.bg_card, border_color=self.border,
            text_color=self.text_primary,
            placeholder_text=f"Enter {label.lower()}",
            corner_radius=6
        )
        entry.pack(fill="x", pady=(5, 0))
        self.fields[key] = entry

    def create_dropdown_field(self, parent, label, key, values: List[str], command=None):
        """Create a labeled dropdown field"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(frame, text=label, font=("Segoe UI", 11),
                    text_color=self.text_primary).pack(anchor="w")
        
        combo = ctk.CTkComboBox(
            frame, values=values, height=40, font=("Segoe UI", 11),
            fg_color=self.bg_card, border_color=self.border,
            button_color=self.accent_blue, dropdown_fg_color=self.bg_card,
            text_color=self.text_primary, corner_radius=6,
            command=command
        )
        combo.pack(fill="x", pady=(5, 0))
        self.fields[key] = combo

    def on_user_selected(self, choice):
        """Handle user selection"""
        try:
            idx = self.user_display_list.index(choice)
            if idx >= 0 and idx < len(self.users_list):
                self.selected_user = self.users_list[idx]
                self.populate_fields()
        except ValueError:
            self.selected_user = None

    def populate_fields(self):
        """Populate form fields with selected user data"""
        if not self.selected_user:
            return
        
        # Populate text fields
        self.fields["fullName"].delete(0, "end")
        self.fields["fullName"].insert(0, self.selected_user.get("fullName", ""))
        
        self.fields["email"].delete(0, "end")
        self.fields["email"].insert(0, self.selected_user.get("email", ""))
        
        self.fields["phoneNumber"].delete(0, "end")
        self.fields["phoneNumber"].insert(0, self.selected_user.get("phoneNumber", ""))
        
        # Set dropdown values
        self.fields["departmentName"].set(self.selected_user.get("departmentName", ""))
        self.fields["positionName"].set(self.selected_user.get("positionName", ""))
        self.fields["levelName"].set(self.selected_user.get("levelName", "") or "")

    def update_user(self):
        """Send update request to API"""
        if not self.selected_user:
            messagebox.showerror("Error", "Please select a user first")
            return
        
        # Prepare data
        update_data = {
            "fullName": self.fields["fullName"].get().strip() or None,
            "email": self.fields["email"].get().strip() or None,
            "phoneNumber": self.fields["phoneNumber"].get().strip() or None,
            "positionName": self.fields["positionName"].get().strip() or None,
            "departmentName": self.fields["departmentName"].get().strip() or None,
            "levelName": self.fields["levelName"].get().strip() or None
        }
        
        # Remove None values
        update_data = {k: v for k, v in update_data.items() if v}
        
        if not update_data:
            messagebox.showerror("Error", "Please fill in at least one field to update")
            return
        
        # Call API
        result = self.api_client.update_user(self.selected_user.get("userId"), update_data)
        
        if isinstance(result, dict) and "error" not in result.get("message", "").lower():
            messagebox.showinfo("Success", f"User updated successfully!\n\nEmployee: {result.get('employeeCode')}")
            self.destroy()
        else:
            error_msg = result.get("message") or result.get("error") if isinstance(result, dict) else str(result)
            messagebox.showerror("Error", f"Failed to update user:\n\n{error_msg}")
