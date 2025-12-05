# src/app/dialogs/DepartmentDialog.py
import customtkinter as ctk

from typing import Optional
from tkinter import messagebox, ttk

class DepartmentDialog:
    """Admin dialog to manage departments - Create / Update / Delete / Set Lead"""
    
    def __init__(self, main_app):
        self.main_app = main_app
        self.api = main_app.api_client
        self.colors = main_app.colors
        
        self.dialog = ctk.CTkToplevel(main_app.root)
        self.dialog.title("Manage Departments")
        self.dialog.geometry("900x620")
        self.dialog.configure(fg_color=self.colors['bg_dark'])
        self.dialog.transient(main_app.root)
        self.dialog.grab_set()
        
        self.departments = []
        self.setup_ui()
        self.load_departments()
    
    def setup_ui(self):
            # Header
            header = ctk.CTkFrame(self.dialog, fg_color=self.colors['accent_purple'], height=70)
            header.pack(fill="x")
            header.pack_propagate(False)
            
            ctk.CTkLabel(header, text="Manage Departments", font=("Segoe UI", 20, "bold"), text_color="white").pack(pady=18)
            
            # Control bar
            controls = ctk.CTkFrame(self.dialog, fg_color="transparent")
            controls.pack(fill="x", padx=20, pady=10)
            
            ctk.CTkButton(
                controls, text="+ Add New Department", width=180, height=38,
                fg_color=self.colors['accent_green'], command=self.show_create_dialog
            ).pack(side="left")
            
            ctk.CTkButton(
                controls, text="Refresh", width=100, height=38,
                fg_color=self.colors['accent_blue'], command=self.load_departments
            ).pack(side="right")
            
            # SCROLLABLE FRAME + TTK TREEVIEW (cách chuẩn & đẹp nhất)
            container = ctk.CTkScrollableFrame(self.dialog, fg_color=self.colors['bg_card'])
            container.pack(fill="both", expand=True, padx=20, pady=10)

            # Tạo Treeview chuẩn tkinter
            columns = ("id", "name", "lead", "actions")
            self.tree = ttk.Treeview(
                container,
                columns=columns,
                show="headings",
                height=20,
                style="Custom.Treeview"
            )
            self.tree.pack(fill="both", expand=True)

            # Styling cho Treeview (đẹp như customtkinter)
            style = ttk.Style()
            style.theme_use("default")
            style.configure("Custom.Treeview",
                            background=self.colors['bg_card'],
                            foreground=self.colors['text_primary'],
                            fieldbackground=self.colors['bg_card'],
                            rowheight=50,
                            font=("Segoe UI", 11))
            style.configure("Custom.Treeview.Heading",
                            background=self.colors['accent_purple'],
                            foreground="white",
                            font=("Segoe UI", 12, "bold"))
            style.map("Custom.Treeview", background=[('selected', self.colors['accent_blue'])])

            # Header columns
            self.tree.heading("id", text="ID")
            self.tree.heading("name", text="Department Name")
            self.tree.heading("lead", text="Lead Employee")
            self.tree.heading("actions", text="Actions")

            self.tree.column("id", width=80, anchor="center")
            self.tree.column("name", width=280, anchor="w")
            self.tree.column("lead", width=280, anchor="w")
            self.tree.column("actions", width=300, anchor="w")
    
    def load_departments(self):
            for item in self.tree.get_children():
                self.tree.delete(item)

            try:
                self.departments = self.api.department_api.get_all_departments()

                for dept in self.departments:
                    dept_id = dept.get('departmentId', 'N/A')
                    name = dept.get('name', 'Unknown')
                    lead_code = dept.get('leadEmployeeCode', '')
                    lead_name = dept.get('leadFullName', 'Not assigned')
                    lead_display = f"{lead_code} - {lead_name}" if lead_code else "Not assigned"

                    item_id = self.tree.insert("", "end", values=(dept_id, name, lead_display, ""))

                    # Tạo frame chứa các nút action
                    action_frame = ctk.CTkFrame(self.tree, fg_color="transparent")
                    btn_edit = ctk.CTkButton(action_frame, text="Edit", width=80,
                                            fg_color=self.colors['accent_blue'],
                                            command=lambda d=dept: self.show_edit_dialog(d))
                    btn_lead = ctk.CTkButton(action_frame, text="Set Lead", width=100,
                                            fg_color=self.colors['accent_orange'],
                                            command=lambda d=dept: self.show_set_lead_dialog(d))
                    btn_del = ctk.CTkButton(action_frame, text="Delete", width=80,
                                        fg_color=self.colors['accent_red'],
                                        command=lambda did=dept_id: self.delete_department(did))

                    btn_edit.pack(side="left", padx=3)
                    btn_lead.pack(side="left", padx=3)
                    btn_del.pack(side="left", padx=3)

                    # Đặt frame vào cột actions
                    self.tree.window_create(item_id, column="actions", window=action_frame)

            except Exception as e:
                messagebox.showerror("Error", f"Không tải được danh sách phòng ban:\n{e}")
    
    def show_create_dialog(self):
        self._show_dept_form(title="Create New Department", dept_data=None)
    
    def show_edit_dialog(self, dept_data: dict):
        self._show_dept_form(title="Edit Department", dept_data=dept_data)
    
    def _show_dept_form(self, title: str, dept_data: Optional[dict]):
        form = ctk.CTkToplevel(self.dialog)
        form.title(title)
        form.geometry("420x240")
        form.configure(fg_color=self.colors['bg_dark'])
        form.transient(self.dialog)
        form.grab_set()
        
        ctk.CTkLabel(form, text="Department Name:", font=("Segoe UI", 12)).pack(pady=(20,5), anchor="w", padx=30)
        name_entry = ctk.CTkEntry(form, width=340)
        name_entry.pack(pady=5, padx=30)
        
        if dept_data:
            name_entry.insert(0, dept_data.get('name', ''))
        
        def submit():
            name = name_entry.get().strip()
            if not name:
                messagebox.showwarning("Warning", "Department name is required!")
                return
            
            try:
                if dept_data:
                    # Update
                    result = self.api.department_api.update_department(
                        dept_data['departmentId'], name
                    )
                else:
                    # Create
                    result = self.api.department_api.create_department(name)
                
                if result:
                    messagebox.showinfo("Success", "Department saved successfully!")
                    form.destroy()
                    self.load_departments()
                else:
                    messagebox.showerror("Error", "Failed to save department")
            except Exception as e:
                messagebox.showerror("Error", str(e))
        
        ctk.CTkButton(form, text="Save", command=submit, fg_color=self.colors['accent_green'], width=300).pack(pady=20)
    
    def show_set_lead_dialog(self, dept: dict):
        form = ctk.CTkToplevel(self.dialog)
        form.title("Set Department Lead")
        form.geometry("460x220")
        form.configure(fg_color=self.colors['bg_dark'])
        form.transient(self.dialog)
        form.grab_set()
        
        ctk.CTkLabel(form, text=f"Department: {dept.get('name')}", font=("Segoe UI", 12, "bold")).pack(pady=(20,10))
        ctk.CTkLabel(form, text="Employee Code of Lead:", font=("Segoe UI", 11)).pack(anchor="w", padx=30)
        
        code_entry = ctk.CTkEntry(form, width=340)
        code_entry.pack(pady=10, padx=30)
        
        def submit():
            code = code_entry.get().strip()
            if not code:
                messagebox.showwarning("Warning", "Employee code required!")
                return
            
            if self.api.department_api.set_department_lead(dept['departmentId'], code):
                messagebox.showinfo("Success", "Department lead assigned!")
                form.destroy()
                self.load_departments()
            else:
                messagebox.showerror("Error", "Failed to set lead")
        
        ctk.CTkButton(form, text="Assign Lead", command=submit, fg_color=self.colors['accent_orange']).pack(pady=15)
    
    def delete_department(self, dept_id: int):
        if messagebox.askyesno("Confirm Delete", "Delete this department?\nThis action cannot be undone!"):
            if self.api.department_api.delete_department(dept_id):
                messagebox.showinfo("Success", "Department deleted")
                self.load_departments()
            else:
                messagebox.showerror("Error", "Failed to delete department")