"""Dialog for viewing all employees in the company - Improved UI"""

import customtkinter as ctk
from tkinter import messagebox, ttk
import tkinter as tk


class ViewAllEmployeesDialog(ctk.CTkToplevel):
    """Dialog to view all employees with detailed information"""
    
    def __init__(self, parent, api_client, colors):
        super().__init__(parent)
        self.api_client = api_client
        self.colors = colors
        
        self.title("All Employees")
        self.geometry("1200x700")
        
        # Colors
        self.bg_dark = colors.get('bg_dark', '#1a1d23')
        self.bg_card = colors.get('bg_card', '#252a34')
        self.accent_green = colors.get('accent_green', '#22c55e')
        self.text_primary = colors.get('text_primary', '#f1f5f9')
        self.text_secondary = colors.get('text_secondary', '#94a3b8')
        self.border = colors.get('border', '#334155')
        
        self.configure(fg_color=self.bg_dark)
        self.transient(parent)
        self.grab_set()
        
        # Center window
        self.update_idletasks()
        try:
            x = (self.winfo_screenwidth() - 1200) // 2
            y = (self.winfo_screenheight() - 700) // 2
            self.geometry(f"+{x}+{y}")
        except: 
            pass
        
        self.setup_ui()

    def setup_ui(self):
        """Setup dialog UI"""
        # Main container with padding
        main_container = ctk.CTkFrame(self, fg_color=self.bg_dark)
        main_container.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Header Section
        header_frame = ctk.CTkFrame(main_container, fg_color=self.bg_card, corner_radius=0)
        header_frame.pack(fill="x", padx=0, pady=0)
        
        # Top accent line
        ctk.CTkFrame(header_frame, fg_color=self.accent_green, height=3).pack(fill="x")
        
        # Header content
        header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_content.pack(fill="x", padx=30, pady=20)
        
        # Title and subtitle
        ctk.CTkLabel(header_content, text="👥 ALL EMPLOYEES", 
                    font=("Segoe UI", 24, "bold"),
                    text_color=self.text_primary,
                    anchor="w").pack(anchor="w")
        
        ctk.CTkLabel(header_content, text="View and manage employee information", 
                    font=("Segoe UI", 12),
                    text_color=self.text_secondary,
                    anchor="w").pack(anchor="w", pady=(5, 0))
        
        # Stats Frame
        stats_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        stats_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        # Employee count label (will be updated)
        self.stats_label = ctk.CTkLabel(stats_frame, 
                                       text="Total Employees: Loading...",
                                       font=("Segoe UI", 13, "bold"),
                                       text_color=self.accent_green)
        self.stats_label.pack(side="left")
        
        # Search frame
        search_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        ctk.CTkLabel(search_frame, text="", font=("Segoe UI", 16)).pack(side="left", padx=(0, 5))
        
        self.search_entry = ctk.CTkEntry(search_frame, 
                                        placeholder_text="Search by name, email, code...",
                                        width=300,
                                        height=36,
                                        fg_color=self.bg_card,
                                        border_color=self.border,
                                        text_color=self.text_primary)
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_employees())
        
        ctk.CTkButton(search_frame, text="Clear", width=80, height=36,
                     fg_color=self.bg_card, 
                     border_width=1, 
                     border_color=self.border,
                     hover_color="#374151", 
                     text_color=self.text_secondary,
                     font=("Segoe UI", 11),
                     command=self.clear_search).pack(side="left", padx=5)
        
        # Table container with border
        table_container = ctk.CTkFrame(main_container, fg_color=self.bg_card, 
                                      corner_radius=10, border_width=1, 
                                      border_color=self.border)
        table_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Create treeview for displaying employees
        tree_frame = ctk.CTkFrame(table_container, fg_color="transparent")
        tree_frame.pack(fill="both", expand=True, padx=2, pady=2)
        
        # Define columns
        columns = ("Code", "Full Name", "Email", "Phone", "Position", "Department", "Status")
        
        # Create treeview
        self.tree = ttk.Treeview(tree_frame, columns=columns, height=20, show="headings")
        
        # Define column headings and widths
        column_widths = {
            "Code": 130,
            "Full Name": 180,
            "Email": 200,
            "Phone": 130,
            "Position": 150,
            "Department": 140,
            "Status": 120
        }
        
        for col in columns:
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(col, width=column_widths[col], anchor="center")
        
        # Enhanced styling for treeview
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Treeview",
                       background=self.bg_card,
                       foreground=self.text_primary,
                       fieldbackground=self.bg_card,
                       borderwidth=0,
                       font=("Segoe UI", 10),
                       rowheight=32)
        
        style.configure("Treeview.Heading",
                       background="#1e293b",
                       foreground=self.text_primary,
                       borderwidth=1,
                       relief="flat",
                       font=("Segoe UI", 10, "bold"))
        
        style.map("Treeview",
                 background=[('selected', self.accent_green)],
                 foreground=[('selected', '#ffffff')])
        
        style.map("Treeview.Heading",
                 background=[('active', '#334155')])
        
        # Add scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        
        self.tree.configure(yscroll=vsb.set, xscroll=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Store all employees for filtering
        self.all_employees = []
        
        # Load and display employees
        self.load_employees()
        
        # Footer with buttons
        footer_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        footer_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # Export button (optional)
        ctk.CTkButton(footer_frame, text=" Export to CSV", 
                     width=140, height=40,
                     fg_color=self.accent_green,
                     hover_color="#16a34a",
                     text_color="#ffffff",
                     font=("Segoe UI", 12, "bold"),
                     corner_radius=8,
                     command=self.export_to_csv).pack(side="left")
        
        # Close button
        ctk.CTkButton(footer_frame, text="✕ Close", 
                     width=120, height=40,
                     fg_color=self.bg_card, 
                     border_width=1, 
                     border_color=self.border,
                     hover_color="#374151", 
                     text_color=self.text_secondary,
                     font=("Segoe UI", 12),
                     corner_radius=8,
                     command=self.destroy).pack(side="right")

    def load_employees(self):
        """Load and display all employees"""
        try:
            employees = self.api_client.get_all_employees()
            
            if not employees:
                messagebox.showwarning("Info", "No employees found")
                self.stats_label.configure(text="Total Employees: 0")
                return
            
            self.all_employees = employees
            self.display_employees(employees)
            
            # Update stats
            self.stats_label.configure(text=f"Total Employees: {len(employees)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load employees:\n{str(e)}")
            self.stats_label.configure(text="Total Employees: Error")

    def display_employees(self, employees):
        """Display employees in the treeview"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add employee data
        for emp in employees:
            status = emp.get("status", "N/A")
            
            # Format status with emoji
            if status == "ACTIVATED":
                status_display = " Active"
            elif status == "DEACTIVATED":
                status_display = " Inactive"
            else:
                status_display = status
            
            values = (
                emp.get("employeeCode", "N/A"),
                emp.get("fullName", "N/A"),
                emp.get("email", "N/A"),
                emp.get("phoneNumber", "N/A"),
                emp.get("positionName", "N/A"),
                emp.get("departmentName", "N/A"),
                status_display
            )
            
            # Add with alternating row colors
            tag = "oddrow" if len(self.tree.get_children()) % 2 == 0 else "evenrow"
            self.tree.insert("", "end", values=values, tags=(tag,))
        
        # Configure row colors
        self.tree.tag_configure("oddrow", background=self.bg_card)
        self.tree.tag_configure("evenrow", background="#2a3441")

    def filter_employees(self):
        """Filter employees based on search query"""
        query = self.search_entry.get().lower().strip()
        
        if not query:
            self.display_employees(self.all_employees)
            self.stats_label.configure(text=f"Total Employees: {len(self.all_employees)}")
            return
        
        # Filter employees
        filtered = [emp for emp in self.all_employees if
                   query in emp.get("employeeCode", "").lower() or
                   query in emp.get("fullName", "").lower() or
                   query in emp.get("email", "").lower() or
                   query in emp.get("phoneNumber", "").lower() or
                   query in emp.get("positionName", "").lower() or
                   query in emp.get("departmentName", "").lower()]
        
        self.display_employees(filtered)
        self.stats_label.configure(text=f"Showing: {len(filtered)} / {len(self.all_employees)} employees")

    def clear_search(self):
        """Clear search field and show all employees"""
        self.search_entry.delete(0, 'end')
        self.display_employees(self.all_employees)
        self.stats_label.configure(text=f"Total Employees: {len(self.all_employees)}")

    def export_to_csv(self):
        """Export employee data to CSV"""
        try:
            from tkinter import filedialog
            import csv
            from datetime import datetime
            
            if not self.all_employees:
                messagebox.showwarning("Warning", "No data to export")
                return
            
            # Ask for save location
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"employees_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if filename:
                with open(filename, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    # Write header
                    writer.writerow(["Employee Code", "Full Name", "Email", "Phone", 
                                   "Position", "Department", "Status"])
                    # Write data
                    for emp in self.all_employees:
                        writer.writerow([
                            emp.get("employeeCode", ""),
                            emp.get("fullName", ""),
                            emp.get("email", ""),
                            emp.get("phoneNumber", ""),
                            emp.get("positionName", ""),
                            emp.get("departmentName", ""),
                            emp.get("status", "")
                        ])
                
                messagebox.showinfo("Success", f"Data exported successfully to:\n{filename}")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export data:\n{str(e)}")