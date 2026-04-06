"""User Status Dialog - Check Face ID Registration Status"""

import customtkinter as ctk
from tkinter import ttk, messagebox
import threading


class UserStatusDialog(ctk.CTkToplevel):
    """Admin Dialog to check user face ID registration status"""
    
    def __init__(self, parent, admin_api, colors): 
        super().__init__(parent)
        
        self.admin_api = admin_api
        self.colors = colors 
        self.title("User Face ID Registration Status")
        self.geometry("1150x680")
        
        # Modern colors
        self.bg_dark = colors.get('bg_dark', '#1e2433')
        self.bg_card = colors.get('bg_card', '#2f3847')
        self.bg_light = colors.get('bg_card_light', '#3a4456')
        self.accent_blue = colors.get('accent_blue', '#5ba4ff')
        self.accent_green = colors.get('accent_green', '#5ce89e')
        self.accent_red = colors.get('accent_red', '#ff7b7b')
        self.text_primary = colors.get('text_primary', '#f5f7fa')
        self.text_secondary = colors.get('text_secondary', '#a0aec0')
        
        self.configure(fg_color=self.bg_dark)
        
        self.transient(parent)
        self.grab_set()
        self.bind('<Escape>', lambda e: self.destroy())
        
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color=self.bg_card, corner_radius=0)
        self.header_frame.pack(fill="x", padx=0, pady=0)
        
        header_inner = ctk.CTkFrame(self.header_frame, fg_color="transparent")
        header_inner.pack(fill="x", padx=24, pady=16)
        
        ctk.CTkLabel(header_inner, text="Employee Face ID Registration Status", 
                     font=("Segoe UI", 20, "bold"),
                     text_color=self.text_primary).pack(side="left")
        
        ctk.CTkButton(header_inner, text="Refresh", width=100, height=36,
                      fg_color=self.accent_blue, hover_color="#4a93ee",
                      font=("Segoe UI", 12, "bold"), corner_radius=8,
                      command=self._load_data).pack(side="right")

        # Column Headers
        self.cols_frame = ctk.CTkFrame(self, height=45, fg_color=self.bg_card)
        self.cols_frame.pack(fill="x", padx=24, pady=(16, 0))
        
        columns = [
            ("ID", 180),          
            ("Name", 220),        
            ("Department", 150),  
            ("Position", 150),    
            ("Face ID", 120),
            ("Action", 120)
        ]
        
        for col_name, width in columns:
            ctk.CTkLabel(self.cols_frame, text=col_name, width=width, anchor="w",
                        font=("Segoe UI", 12, "bold"),
                        text_color=self.text_primary).pack(side="left", padx=8, pady=12)

        # Scrollable List
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.pack(fill="both", expand=True, padx=24, pady=12)

    def _load_data(self):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
            
        loading_lbl = ctk.CTkLabel(self.scroll_frame, text="Loading data...",
                                   font=("Segoe UI", 14), text_color=self.text_secondary)
        loading_lbl.pack(pady=24)
        
        threading.Thread(target=self._fetch_and_display, daemon=True).start()

    def _fetch_and_display(self):
        users = self.admin_api.get_users_status()
        self.after(0, lambda: self._render_rows(users))

    def _render_rows(self, users):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not users:
            ctk.CTkLabel(self.scroll_frame, text="No users found or connection error!",
                        font=("Segoe UI", 14), text_color=self.accent_red).pack(pady=24)
            return

        for user in users:
            self._create_row(user)

    def _create_row(self, user):
        row_frame = ctk.CTkFrame(self.scroll_frame, fg_color=self.bg_card, corner_radius=8, height=50)
        row_frame.pack(fill="x", pady=4)
        row_frame.pack_propagate(False)
        
        inner = ctk.CTkFrame(row_frame, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=8, pady=8)
        
        emp_code = user.get('employeeCode', 'N/A')
        full_name = user.get('fullName', 'Unknown')
        dept = user.get('departmentName', 'N/A')
        pos = user.get('positionName', 'N/A')
        is_reg = user.get('faceRegistered', False) 
        
        reg_color = self.accent_green if is_reg else self.accent_red
        reg_text = "Registered" if is_reg else "Missing"
        
        # Create read-only entry for copyable text
        def create_entry(parent, text, width):
            entry = ctk.CTkEntry(parent, width=width, height=30, 
                                fg_color="transparent", border_width=0, 
                                text_color=self.text_primary,
                                font=("Segoe UI", 12))
            entry.insert(0, text)
            entry.configure(state='readonly')
            entry.pack(side="left", padx=4)
            entry.bind('<Button-1>', lambda e: entry.focus_set())
            return entry

        create_entry(inner, emp_code, 180)
        create_entry(inner, full_name, 220)
        create_entry(inner, dept, 150)
        create_entry(inner, pos, 150)
        
        # Status badge
        status_frame = ctk.CTkFrame(inner, fg_color="transparent", width=120)
        status_frame.pack(side="left", padx=4)
        status_frame.pack_propagate(False)
        
        ctk.CTkLabel(status_frame, text=reg_text, font=("Segoe UI", 12, "bold"),
                    text_color=reg_color).pack(side="left")
        
        # Delete button (only if registered)
        action_frame = ctk.CTkFrame(inner, fg_color="transparent", width=120)
        action_frame.pack(side="left", padx=4)
        
        if is_reg:
            ctk.CTkButton(action_frame, text="Delete", width=90, height=30,
                         fg_color=self.accent_red, hover_color="#e86a6a",
                         font=("Segoe UI", 11, "bold"), corner_radius=6,
                         command=lambda: self._handle_delete_face(emp_code, full_name)).pack()

    def _handle_delete_face(self, emp_code, full_name):
        if not emp_code:
            messagebox.showwarning("Missing Data", "Employee code not found.")
            return
            
        confirm = messagebox.askyesno(
            "Delete Face ID",
            f"Delete face registration for {full_name} ({emp_code})?\nThis cannot be undone."
        )
        if not confirm:
            return
            
        try:
            result = self.admin_api.delete_face_vector(emp_code)
            if isinstance(result, dict) and result.get('success'):
                messagebox.showinfo("Success", f"Face registration deleted for {full_name}.")
                self._load_data()
            elif result is True:
                messagebox.showinfo("Success", f"Face registration deleted for {full_name}.")
                self._load_data()
            else:
                msg = result.get('message', 'Unknown error.') if isinstance(result, dict) else 'Unknown error.'
                messagebox.showerror("Failed", f"Could not delete face registration.\n{msg}")
        except Exception as e:
            messagebox.showerror("API Error", f"Error deleting face registration:\n{str(e)}")
