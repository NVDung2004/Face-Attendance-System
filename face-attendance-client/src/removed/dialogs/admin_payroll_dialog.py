# """Admin Payroll Management Dialog - View all, adjust salary, calculate payroll"""

# import customtkinter as ctk
# from tkinter import messagebox
# from datetime import datetime
# from typing import Optional


# class AdminPayrollDialog:
#     """Admin dialog to manage company payroll"""
    
#     def __init__(self, main_app):
#         self.main_app = main_app
#         self.colors = main_app.colors
#         self.api_client = main_app.api_client
        
#         # Create dialog
#         self.dialog = ctk.CTkToplevel(main_app.root)
#         self.dialog.title("👑 Admin Payroll Management")
#         self.dialog.geometry("1100x750")
#         self.dialog.configure(fg_color=self.colors['bg_dark'])
#         self.dialog.transient(main_app.root)
#         self.dialog.grab_set()
        
#         # Current month/year
#         now = datetime.now()
#         self.current_month = now.month
#         self.current_year = now.year
        
#         self.setup_ui()
#         self.load_payroll_data()
    
#     @staticmethod
#     def _safe_format(value, default=0):
#         """Safe format number with comma separator"""
#         try:
#             if value is None:
#                 return f"{default:,.0f}"
#             return f"{float(value):,.0f}"
#         except (ValueError, TypeError):
#             return f"{default:,.0f}"
    
#     def setup_ui(self):
#         """Setup UI"""
#         # Header
#         header = ctk.CTkFrame(self.dialog, fg_color=self.colors['accent_purple'], height=80)
#         header.pack(fill=ctk.X)
#         header.pack_propagate(False)
        
#         ctk.CTkLabel(
#             header,
#             text="👑 Admin Payroll Management",
#             font=("Segoe UI", 22, "bold"),
#             text_color="white"
#         ).pack(side=ctk.LEFT, padx=30, pady=20)
        
#         # Month/Year selector
#         period_frame = ctk.CTkFrame(header, fg_color="transparent")
#         period_frame.pack(side=ctk.RIGHT, padx=30)
        
#         ctk.CTkLabel(
#             period_frame,
#             text="Period:",
#             font=("Segoe UI", 12),
#             text_color="white"
#         ).pack(side=ctk.LEFT, padx=(0, 10))
        
#         self.month_var = ctk.StringVar(value=str(self.current_month))
#         month_dropdown = ctk.CTkOptionMenu(
#             period_frame,
#             values=[str(i) for i in range(1, 13)],
#             variable=self.month_var,
#             command=lambda _: self.load_payroll_data(),
#             width=70
#         )
#         month_dropdown.pack(side=ctk.LEFT, padx=5)
        
#         self.year_var = ctk.StringVar(value=str(self.current_year))
#         year_dropdown = ctk.CTkOptionMenu(
#             period_frame,
#             values=[str(self.current_year - 1), str(self.current_year), str(self.current_year + 1)],
#             variable=self.year_var,
#             command=lambda _: self.load_payroll_data(),
#             width=80
#         )
#         year_dropdown.pack(side=ctk.LEFT, padx=5)
        
#         # Content
#         content = ctk.CTkScrollableFrame(self.dialog, fg_color=self.colors['bg_dark'])
#         content.pack(fill=ctk.BOTH, expand=True, padx=20, pady=20)
        
#         self.content_frame = content
    
#     def load_payroll_data(self):
#         """Load payroll data for all employees"""
#         try:
#             # Clear content
#             for widget in self.content_frame.winfo_children():
#                 widget.destroy()
            
#             month = int(self.month_var.get())
#             year = int(self.year_var.get())
            
#             print(f" Loading payroll for {month}/{year}...")
            
#             # Get all payroll
#             payroll_list = self.api_client.get_all_payroll(month=month, year=year)
            
#             print(f" Received {len(payroll_list)} payroll records")
            
#             if not payroll_list:
#                 ctk.CTkLabel(
#                     self.content_frame,
#                     text="📭 No payroll data found for this period",
#                     font=("Segoe UI", 14),
#                     text_color=self.colors['text_secondary']
#                 ).pack(pady=50)
#                 return
            
#             #  DEBUG: Print first record
#             if payroll_list:
#                 print(f" Sample record: {payroll_list[0]}")
            
#             #  FIX: Safe calculation for total payroll
#             total_payroll = 0
#             valid_records = []
            
#             for p in payroll_list:
#                 try:
#                     net = p.get('netSalary')
#                     if net is not None:
#                         total_payroll += float(net)
#                     valid_records.append(p)
#                 except (ValueError, TypeError) as e:
#                     print(f" Skipping invalid record: {p.get('employeeCode')} - {e}")
#                     continue
            
#             if not valid_records:
#                 ctk.CTkLabel(
#                     self.content_frame,
#                     text=" All payroll records have invalid data",
#                     font=("Segoe UI", 14),
#                     text_color=self.colors['accent_orange']
#                 ).pack(pady=50)
#                 return
            
#             # Summary card
#             summary = ctk.CTkFrame(self.content_frame, fg_color=self.colors['accent_green'], corner_radius=10)
#             summary.pack(fill=ctk.X, pady=(0, 20))
            
#             ctk.CTkLabel(
#                 summary,
#                 text=f"💰 Total Company Payroll: {total_payroll:,.0f} VND",
#                 font=("Segoe UI", 18, "bold"),
#                 text_color="white"
#             ).pack(pady=20)
            
#             ctk.CTkLabel(
#                 summary,
#                 text=f"👥 {len(valid_records)} Employees",
#                 font=("Segoe UI", 12),
#                 text_color="white"
#             ).pack(pady=(0, 10))
            
#             # Table header
#             header_row = ctk.CTkFrame(self.content_frame, fg_color=self.colors['bg_card'])
#             header_row.pack(fill=ctk.X, pady=(10, 0))
            
#             headers = [
#                 ("Employee Code", 150),
#                 ("Full Name", 200),
#                 ("Level", 100),
#                 ("Base Salary", 120),
#                 ("Net Salary", 120),
#                 ("Actions", 180)
#             ]
            
#             for text, width in headers:
#                 ctk.CTkLabel(
#                     header_row,
#                     text=text,
#                     font=("Segoe UI", 11, "bold"),
#                     text_color=self.colors['text_primary'],
#                     width=width
#                 ).pack(side=ctk.LEFT, padx=5, pady=10)
            
#             # Employee rows
#             for payroll in valid_records:
#                 try:
#                     self._create_payroll_row(self.content_frame, payroll)
#                 except Exception as row_error:
#                     print(f" Error creating row for {payroll.get('employeeCode')}: {row_error}")
#                     continue
        
#         except Exception as e:
#             import traceback
#             traceback.print_exc()
            
#             #  Show error in UI
#             error_label = ctk.CTkLabel(
#                 self.content_frame,
#                 text=f" Error loading payroll:\n{str(e)}",
#                 font=("Segoe UI", 12),
#                 text_color=self.colors['accent_red'],
#                 wraplength=800
#             )
#             error_label.pack(pady=50)
            
#             messagebox.showerror("Error", f"Failed to load payroll:\n{str(e)}")
    
#     def _create_payroll_row(self, parent, payroll: dict):
#         """Create a safe and clean payroll row"""
#         def fmt(value, default="—"):
#             if value is None:
#                 return default
#             try:
#                 return f"{float(value):,.0f}"
#             except:
#                 return default

#         row = ctk.CTkFrame(parent, fg_color=self.colors['bg_card'], corner_radius=8)
#         row.pack(fill=ctk.X, pady=5)

#         # Employee Code
#         ctk.CTkLabel(
#             row,
#             text=payroll.get('employeeCode', 'N/A'),
#             font=("Segoe UI", 10),
#             text_color=self.colors['text_primary'],
#             width=140
#         ).pack(side=ctk.LEFT, padx=5, pady=10)

#         # Full Name
#         ctk.CTkLabel(
#             row,
#             text=payroll.get('fullName', 'N/A'),
#             font=("Segoe UI", 10),
#             text_color=self.colors['text_primary'],
#             width=180
#         ).pack(side=ctk.LEFT, padx=5)

#         # Level
#         ctk.CTkLabel(
#             row,
#             text=payroll.get('levelName', '—'),
#             font=("Segoe UI", 10),
#             text_color=self.colors['accent_blue'],
#             width=100
#         ).pack(side=ctk.LEFT, padx=5)

#         # Base Salary
#         ctk.CTkLabel(
#             row,
#             text=fmt(payroll.get('baseSalary')),
#             font=("Segoe UI", 10),
#             text_color=self.colors['text_secondary'],
#             width=120
#         ).pack(side=ctk.LEFT, padx=5)

#         # Net Salary
#         ctk.CTkLabel(
#             row,
#             text=fmt(payroll.get('netSalary')),
#             font=("Segoe UI", 10, "bold"),
#             text_color=self.colors['accent_green'],
#             width=120
#         ).pack(side=ctk.LEFT, padx=5)

#         # Adjustment (Bonus/Penalty)
#         adj_text = "—"
#         amt = payroll.get("adjustmentAmount")
#         reason = payroll.get("adjustmentReason")

#         if amt is not None:
#             if float(amt) >= 0:
#                 adj_text = f"⬆ +{fmt(amt)}"
#             else:
#                 adj_text = f"⬇ {fmt(amt)}"

#             if reason:
#                 adj_text += f"\n {reason}"

#         ctk.CTkLabel(
#             row,
#             text=adj_text,
#             font=("Segoe UI", 10),
#             text_color=self.colors['accent_orange'],
#             width=160,
#             justify="left"
#         ).pack(side=ctk.LEFT, padx=5)

#         # Actions
#         actions = ctk.CTkFrame(row, fg_color="transparent")
#         actions.pack(side=ctk.LEFT, padx=5)

#         emp_code = payroll.get('employeeCode')

#         ctk.CTkButton(
#             actions,
#             text=" Details",
#             width=80,
#             command=lambda: self.show_employee_detail(emp_code),
#             fg_color=self.colors['accent_blue']
#         ).pack(side=ctk.LEFT, padx=3)

#         ctk.CTkButton(
#             actions,
#             text=" Adjust",
#             width=80,
#             command=lambda: self.show_adjust_dialog(emp_code),
#             fg_color=self.colors['accent_orange']
#         ).pack(side=ctk.LEFT, padx=3)

    
#     def show_employee_detail(self, employee_code: str):
#         """Show detailed salary for employee"""
#         try:
#             month = int(self.month_var.get())
#             year = int(self.year_var.get())
            
#             print(f" Showing detail for {employee_code} ({month}/{year})...")
            
#             salary_data = self.api_client.get_employee_salary(employee_code, month, year)
            
#             print(f" Received data: {salary_data}")
            
#             if salary_data:
#                 print(" Opening SalaryViewDialog...")
#                 from app.dialogs.salary_diaglog import SalaryViewDialog
#                 SalaryViewDialog(self.main_app, salary_data)
#             else:
#                 print(" No salary data returned")
#                 messagebox.showwarning("No Data", f"No salary data found for {employee_code} in {month}/{year}")
        
#         except Exception as e:
#             import traceback
#             traceback.print_exc()
#             messagebox.showerror("Error", f"Failed to load salary details:\n{str(e)}")
   
   
#     def show_adjust_dialog(self, employee_code: str):
#         """Show dialog to adjust salary (bonus/deduction)"""
#         adjust_dialog = ctk.CTkToplevel(self.dialog)
#         adjust_dialog.title("Adjust Salary")
#         adjust_dialog.geometry("500x500")
#         adjust_dialog.configure(fg_color=self.colors['bg_dark'])
#         adjust_dialog.transient(self.dialog)
#         adjust_dialog.grab_set()
        
#         # Header
#         header = ctk.CTkFrame(adjust_dialog, fg_color=self.colors['accent_orange'], height=70)
#         header.pack(fill=ctk.X)
#         header.pack_propagate(False)
        
#         ctk.CTkLabel(
#             header,
#             text=f" Adjust Salary - {employee_code}",
#             font=("Segoe UI", 18, "bold"),
#             text_color="white"
#         ).pack(pady=20)
        
#         # Content
#         content = ctk.CTkFrame(adjust_dialog, fg_color=self.colors['bg_dark'])
#         content.pack(fill=ctk.BOTH, expand=True, padx=30, pady=30)
        
#         #  FIX: CHỈ MỘT FIELD CHO ADJUSTMENT AMOUNT
#         ctk.CTkLabel(
#             content,
#             text="💰 Adjustment Amount (VND):",
#             font=("Segoe UI", 12, "bold"),
#             text_color=self.colors['text_primary']
#         ).pack(anchor="w", pady=(0, 5))
        
#         amount_entry = ctk.CTkEntry(
#             content,
#             placeholder_text="Positive = Bonus, Negative = Deduction (e.g., 500000 or -200000)",
#             width=430,
#             height=40,
#             font=("Segoe UI", 12)
#         )
#         amount_entry.pack(pady=(0, 15))
        
#         # Info
#         info_frame = ctk.CTkFrame(content, fg_color=self.colors['bg_card'], corner_radius=8)
#         info_frame.pack(fill=ctk.X, pady=(0, 15))
        
#         ctk.CTkLabel(
#             info_frame,
#             text=" Examples:\n"
#                 "  • +500,000 = Bonus 500k\n"
#                 "  • -200,000 = Deduct 200k",
#             font=("Segoe UI", 10),
#             text_color=self.colors['text_secondary'],
#             justify="left"
#         ).pack(padx=15, pady=10)
        
#         # Reason
#         ctk.CTkLabel(
#             content,
#             text=" Reason:",
#             font=("Segoe UI", 12, "bold"),
#             text_color=self.colors['text_primary']
#         ).pack(anchor="w", pady=(0, 5))
        
#         reason_text = ctk.CTkTextbox(
#             content,
#             height=100,
#             width=430,
#             font=("Segoe UI", 12)
#         )
#         reason_text.pack(pady=(0, 20))
        
#         # Submit
#         def submit_adjustment():
#             try:
#                 amount_str = amount_entry.get().strip().replace(',', '')
#                 reason = reason_text.get("1.0", "end-1c").strip()
                
#                 if not amount_str:
#                     messagebox.showwarning("Warning", "Please enter adjustment amount!")
#                     return
                
#                 if not reason:
#                     messagebox.showwarning("Warning", "Please enter reason!")
#                     return
                
#                 try:
#                     adjustment_amount = float(amount_str)
#                 except ValueError:
#                     messagebox.showerror("Error", "Invalid number format!")
#                     return
                
#                 if adjustment_amount == 0:
#                     messagebox.showerror("Error", "Amount cannot be zero!")
#                     return
                
#                 month = int(self.month_var.get())
#                 year = int(self.year_var.get())
                
#                 #  CALL API VỚI ĐÚNG PARAMETERS
#                 result = self.api_client.adjust_payroll(
#                     employee_code=employee_code,
#                     month=month,
#                     year=year,
#                     adjustment_amount=adjustment_amount,
#                     reason=reason
#                 )
                
#                 if result:
#                     adj_type = "Bonus" if adjustment_amount > 0 else "Deduction"
#                     messagebox.showinfo(
#                         "Success",
#                         f" Salary adjusted for {employee_code}!\n\n"
#                         f"Type: {adj_type}\n"
#                         f"Amount: {abs(adjustment_amount):,.0f} VND\n"
#                         f"Reason: {reason}\n\n"
#                         f"Updated Net Salary: {self._safe_format(result.get('netSalary'))}"  # ← HIỂN THỊ LUÔN
#                     )
#                     adjust_dialog.destroy()
                    
#                     #  DELAY 500MS TRƯỚC KHI RELOAD
#                     self.main_app.root.after(300, self.load_payroll_data)
            
#             except Exception as e:
#                 import traceback
#                 traceback.print_exc()
#                 messagebox.showerror("Error", f"Error: {str(e)}")
        
#         ctk.CTkButton(
#             content,
#             text=" Submit Adjustment",
#             command=submit_adjustment,
#             height=45,
#             font=("Segoe UI", 13, "bold"),
#             fg_color=self.colors['accent_green'],
#             hover_color=self.colors['accent_green']
#         ).pack(fill=ctk.X)


# __all__ = ['AdminPayrollDialog']