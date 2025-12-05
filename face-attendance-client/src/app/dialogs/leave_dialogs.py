# """Leave management dialogs."""

# import tkinter as tk
# from tkinter import messagebox, simpledialog, ttk
# from datetime import date

# class LeaveDialogs:
#     """Leave management dialog handlers"""
    
#     def __init__(self, main_app):
#         self.main_app = main_app
#         self.colors = main_app.colors
#         self.leave_result_text = None
#         self.leave_result_text = None
#     def manage_leaves(self):
#         """Manage leaves - Admin only"""
#         if not self.main_app.admin_logged_in:
#             messagebox.showwarning("Access Denied", "Admin login required!")
#             return
        
#         dialog = tk.Toplevel(self.main_app.root)
#         dialog.title("Manage Leaves")
#         dialog.geometry("800x700")
#         dialog.configure(bg=self.colors['bg_dark'])
#         dialog.grab_set()
        
#         # Header
#         header = tk.Frame(dialog, bg=self.colors['accent_cyan'], height=60)
#         header.pack(fill=tk.X)
#         header.pack_propagate(False)
        
#         tk.Label(header, text="📁 Manage Leaves", font=("Segoe UI", 14, "bold"),
#                 bg=self.colors['accent_cyan'], fg="white").pack(expand=True)
        
#         # Button frame
#         button_frame = tk.Frame(dialog, bg=self.colors['bg_dark'])
#         button_frame.pack(fill=tk.X, padx=20, pady=20)
        
#         buttons_data = [
#             ("View Pending", lambda: self.view_pending_leaves(dialog), self.colors['accent_cyan']),
#             ("Approve", lambda: self.approve_leave_dialog(dialog), self.colors['accent_green']),
#             ("Reject", lambda: self.reject_leave_dialog(dialog), self.colors['accent_red']),
#             ("By Employee", lambda: self.view_employee_leaves(dialog), self.colors['accent_purple']),
#             ("By Date", lambda: self.view_leaves_by_date(dialog), self.colors['accent_orange']),
#         ]
        
#         for text, cmd, color in buttons_data:
#             btn = tk.Button(button_frame, text=text, command=cmd,
#                            bg=color, fg="white",
#                            font=("Segoe UI", 9, "bold"),
#                            relief=tk.FLAT, cursor="hand2",
#                            padx=15, pady=8)
#             btn.pack(side=tk.LEFT, padx=5)
        
#         # Result frame
#         result_frame = tk.Frame(dialog, bg=self.colors['bg_card'])
#         result_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
#         scrollbar = ttk.Scrollbar(result_frame)
#         scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
#         self.leave_result_text = tk.Text(result_frame, bg=self.colors['bg_card'], 
#                                         fg=self.colors['text_primary'],
#                                         font=("Consolas", 10),
#                                         yscrollcommand=scrollbar.set,
#                                         relief=tk.FLAT, padx=15, pady=15)
#         self.leave_result_text.pack(fill=tk.BOTH, expand=True)
#         scrollbar.config(command=self.leave_result_text.yview)
        
#         # Load pending by default
#         self.view_pending_leaves(dialog)
#     def show_my_leaves_dialog(self):
#         dialog = tk.Toplevel(self.main_app.root)
#         dialog.title("My Leave Requests")
#         dialog.geometry("500x400")
#         dialog.configure(bg=self.colors['bg_card'])
#         dialog.grab_set()

#         self.leave_result_text = tk.Text(dialog, height=10, width=50, bg="#f5f5f5", fg="#333")
#         self.leave_result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=(5, 0))

#         self.view_my_leaves()
        
#     def view_pending_leaves(self, parent):
#         """View pending leave requests"""
#         leaves = self.main_app.api_client.get_pending_leaves()
        
#         self.leave_result_text.delete("1.0", tk.END)
        
#         if leaves:
#             self.leave_result_text.insert(tk.END, "═" * 60 + "\n")
#             self.leave_result_text.insert(tk.END, "  PENDING LEAVE REQUESTS\n")
#             self.leave_result_text.insert(tk.END, "═" * 60 + "\n\n")
            
#         for i, leave in enumerate(leaves, 1):
#             self.leave_result_text.insert(tk.END, f"  #{i}  ID: {leave.get('id')}\n")
#             self.leave_result_text.insert(
#                 tk.END,
#                 f"      Employee: {leave.get('employeeCode')} - {leave.get('fullName')}\n"
#             )
#             self.leave_result_text.insert(
#                 tk.END,
#                 f"      Type: {leave.get('leaveType')}  |  Date: {leave.get('leaveDate')}\n"
#             )
#             self.leave_result_text.insert(
#                 tk.END,
#                 f"      Reason: {leave.get('reason')}\n"
#             )
#             self.leave_result_text.insert(tk.END, "  " + "─" * 56 + "\n\n")
#         else:
#             self.leave_result_text.insert(tk.END, "\n  ℹ️ No pending requests found.\n")
    
#     def approve_leave_dialog(self, parent):
#         """Approve leave dialog"""
#         leave_id = simpledialog.askinteger("Approve Leave", "Enter Leave ID:")
#         if leave_id:
#             note = simpledialog.askstring("Admin Note", "Admin note (optional):")
            
#             if self.main_app.api_client.approve_leave(leave_id, note):
#                 messagebox.showinfo("Success", f"✅ Leave {leave_id} approved!")
#                 self.view_pending_leaves(parent)
#             else:
#                 messagebox.showerror("Error", "❌ Failed to approve leave")
    
#     def reject_leave_dialog(self, parent):
#         """Reject leave dialog"""
#         leave_id = simpledialog.askinteger("Reject Leave", "Enter Leave ID:")
#         if leave_id:
#             reason = simpledialog.askstring("Rejection Reason", "Reason (optional):")
            
#             if self.main_app.api_client.reject_leave(leave_id, reason):
#                 messagebox.showinfo("Success", f"✅ Leave {leave_id} rejected!")
#                 self.view_pending_leaves(parent)
#             else:
#                 messagebox.showerror("Error", "❌ Failed to reject leave")
    
#     def view_employee_leaves(self, parent):
#         """View employee leaves"""
#         emp_code = simpledialog.askstring("Employee Leaves", "Enter Employee Code:")
#         if emp_code:
#             leaves = self.main_app.api_client.get_employee_leaves(emp_code)
            
#             self.leave_result_text.delete("1.0", tk.END)
            
#             if leaves:
#                 self.leave_result_text.insert(tk.END, "═" * 60 + "\n")
#                 self.leave_result_text.insert(tk.END, f"  LEAVES FOR {emp_code}\n")
#                 self.leave_result_text.insert(tk.END, "═" * 60 + "\n\n")
                
#                 for leave in leaves:
#                     self.leave_result_text.insert(tk.END, f"  ID: {leave.get('id')}  |  {leave.get('leaveType')}\n")
#                     self.leave_result_text.insert(tk.END, f"  Date: {leave.get('leaveDate')}  |  Status: {leave.get('status')}\n")
#                     self.leave_result_text.insert(tk.END, f"  Reason: {leave.get('reason')}\n")
#                     self.leave_result_text.insert(tk.END, "  " + "─" * 56 + "\n\n")
#             else:
#                 self.leave_result_text.insert(tk.END, f"\n  ℹ️ No leaves found for {emp_code}.\n")
    
#     def view_leaves_by_date(self, parent):
#         """View leaves by date"""
#         date_str = simpledialog.askstring("Leaves by Date", "Enter Date (YYYY-MM-DD):", 
#                                          initialvalue=str(date.today()))
#         if date_str:
#             leaves = self.main_app.api_client.get_leaves_by_date(date_str)
            
#             self.leave_result_text.delete("1.0", tk.END)
            
#             if leaves:
#                 self.leave_result_text.insert(tk.END, "═" * 60 + "\n")
#                 self.leave_result_text.insert(tk.END, f"  LEAVES FOR {date_str}\n")
#                 self.leave_result_text.insert(tk.END, "═" * 60 + "\n\n")
                
#                 for leave in leaves:
#                     user = leave.get('user', {})
#                     self.leave_result_text.insert(tk.END, f"  {user.get('employeeCode')} - {user.get('fullName')}\n")
#                     self.leave_result_text.insert(tk.END, f"  Type: {leave.get('leaveType')}  |  Status: {leave.get('status')}\n")
#                     self.leave_result_text.insert(tk.END, "  " + "─" * 56 + "\n\n")
#             else:
#                 self.leave_result_text.insert(tk.END, f"\n  ℹ️ No leaves found for {date_str}.\n")