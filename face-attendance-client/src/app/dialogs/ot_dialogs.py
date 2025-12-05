# """OT (Overtime) Request Dialogs - Enhanced with Calendar, Table View, Sorting, Pagination & Admin Notes"""

# import customtkinter as ctk
# from datetime import datetime, timedelta
# from typing import Optional, Dict, Any
# import calendar as cal_module
# from tkinter import messagebox, ttk


# OT_TYPE_MAPPING = {
#     "NORMAL": "Regular Working Day",
#     "WEEKEND": "Saturday / Sunday",
#     "HOLIDAY": "Public Holiday"
# }

# DISPLAY_TO_ENUM = {v: k for k, v in OT_TYPE_MAPPING.items()}

# STATUS_COLORS = {
#     'PENDING': '#FF9800',
#     'APPROVED': '#4CAF50',
#     'REJECTED': '#F44336'
# }


# class CalendarPicker(ctk.CTkToplevel):
#     """Calendar widget for date selection"""
#     def __init__(self, parent, callback=None):
#         super().__init__(parent)
#         self.title("Select Date")
#         self.geometry("350x380")
#         self.resizable(False, False)
#         self.callback = callback
#         self.selected_date = None
        
#         self.configure(fg_color="#1E1E1E")
        
#         # Header
#         header = ctk.CTkFrame(self, fg_color="#0078D4", height=60)
#         header.pack(fill=ctk.X)
#         header.pack_propagate(False)
        
#         ctk.CTkLabel(
#             header,
#             text="Select Date",
#             font=("Segoe UI", 18, "bold"),
#             text_color="white"
#         ).pack(pady=15)
        
#         # Navigation
#         self.current_date = datetime.now()
#         nav_frame = ctk.CTkFrame(self, fg_color="#1E1E1E")
#         nav_frame.pack(fill=ctk.X, padx=15, pady=12)
        
#         ctk.CTkButton(
#             nav_frame,
#             text="<",
#             command=self.prev_month,
#             width=45,
#             height=35,
#             fg_color="#0078D4",
#             hover_color="#005A9E",
#             font=("Segoe UI", 16, "bold")
#         ).pack(side=ctk.LEFT)
        
#         self.month_label = ctk.CTkLabel(
#             nav_frame,
#             text=self.current_date.strftime("%B %Y"),
#             font=("Segoe UI", 15, "bold"),
#             text_color="#FFFFFF"
#         )
#         self.month_label.pack(side=ctk.LEFT, expand=True)
        
#         ctk.CTkButton(
#             nav_frame,
#             text=">",
#             command=self.next_month,
#             width=45,
#             height=35,
#             fg_color="#0078D4",
#             hover_color="#005A9E",
#             font=("Segoe UI", 16, "bold")
#         ).pack(side=ctk.RIGHT)
        
#         # Calendar grid
#         self.cal_frame = ctk.CTkFrame(self, fg_color="#1E1E1E")
#         self.cal_frame.pack(fill=ctk.BOTH, expand=True, padx=15, pady=10)
        
#         self.draw_calendar()
    
#     def draw_calendar(self):
#         """Draw calendar grid"""
#         for widget in self.cal_frame.winfo_children():
#             widget.destroy()
        
#         year = self.current_date.year
#         month = self.current_date.month
        
#         weekdays = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]
#         for i, day in enumerate(weekdays):
#             ctk.CTkLabel(
#                 self.cal_frame,
#                 text=day,
#                 font=("Segoe UI", 11, "bold"),
#                 text_color="#0078D4",
#                 width=40
#             ).grid(row=0, column=i, padx=2, pady=5)
        
#         cal = cal_module.monthcalendar(year, month)
#         today = datetime.now()
        
#         for week_num, week in enumerate(cal, 1):
#             for day_num, day in enumerate(week):
#                 if day == 0:
#                     ctk.CTkLabel(self.cal_frame, text="", width=40).grid(
#                         row=week_num, column=day_num, padx=2, pady=2
#                     )
#                 else:
#                     is_today = (day == today.day and month == today.month and year == today.year)
#                     btn = ctk.CTkButton(
#                         self.cal_frame,
#                         text=str(day),
#                         width=40,
#                         height=35,
#                         fg_color="#0078D4" if is_today else "#2D2D2D",
#                         hover_color="#005A9E",
#                         font=("Segoe UI", 12, "bold"),
#                         command=lambda d=day: self.select_date(d)
#                     )
#                     btn.grid(row=week_num, column=day_num, padx=2, pady=2)
    
#     def select_date(self, day):
#         """Handle date selection"""
#         self.selected_date = datetime(
#             self.current_date.year,
#             self.current_date.month,
#             day
#         ).strftime("%Y-%m-%d")
        
#         if self.callback:
#             self.callback(self.selected_date)
#         self.destroy()
    
#     def prev_month(self):
#         """Go to previous month"""
#         first_day = self.current_date.replace(day=1)
#         self.current_date = first_day - timedelta(days=1)
#         self.month_label.configure(text=self.current_date.strftime("%B %Y"))
#         self.draw_calendar()
    
#     def next_month(self):
#         """Go to next month"""
#         last_day = self.current_date.replace(day=28)
#         self.current_date = last_day + timedelta(days=4)
#         self.month_label.configure(text=self.current_date.strftime("%B %Y"))
#         self.draw_calendar()


# class AdminNoteDialog(ctk.CTkToplevel):
#     """Dialog to input admin note for approve/reject"""
#     def __init__(self, parent, ot_data, action, callback):
#         super().__init__(parent)
#         action_text = "Approve" if action == "APPROVED" else "Reject"
#         self.title(f"{action_text} OT Request")
#         self.geometry("600x550")
#         self.resizable(False, False)
#         self.result = None
#         self.callback = callback
        
#         self.transient(parent)
#         self.grab_set()
        
#         self.configure(fg_color="#1E1E1E")
        
#         # Color based on action
#         action_color = "#4CAF50" if action == "APPROVED" else "#F44336"
        
#         # Header
#         header = ctk.CTkFrame(self, fg_color=action_color, height=70)
#         header.pack(fill=ctk.X)
#         header.pack_propagate(False)
        
#         action_text = "Approve OT Request" if action == "APPROVED" else "Reject OT Request"
#         ctk.CTkLabel(
#             header,
#             text=action_text,
#             font=("Segoe UI", 20, "bold"),
#             text_color="white"
#         ).pack(pady=18)
        
#         # Content
#         content = ctk.CTkFrame(self, fg_color="#1E1E1E")
#         content.pack(fill=ctk.BOTH, expand=True, padx=30, pady=25)
        
#         # Display OT request info
#         info_frame = ctk.CTkFrame(content, fg_color="#252525", corner_radius=8)
#         info_frame.pack(fill=ctk.X, pady=(0, 20))
        
#         # Employee
#         ctk.CTkLabel(
#             info_frame,
#             text=f"Employee: {ot_data.get('requesterFullName', 'Unknown')}",
#             font=("Segoe UI", 13),
#             text_color="#FFFFFF"
#         ).pack(anchor="w", padx=15, pady=(12, 5))
        
#         # Date
#         date_str = ot_data.get('requestDate', 'N/A')
#         if 'T' in date_str:
#             date_str = date_str.split('T')[0]
#         ctk.CTkLabel(
#             info_frame,
#             text=f"Date: {date_str} | Hours: {ot_data.get('requestHours', 0)}",
#             font=("Segoe UI", 13),
#             text_color="#B0B0B0"
#         ).pack(anchor="w", padx=15, pady=(5, 12))
        
#         # Admin Note label
#         ctk.CTkLabel(
#             content,
#             text=f"Admin Note ({'Approval' if action == 'APPROVED' else 'Rejection'} reason):",
#             font=("Segoe UI", 14, "bold"),
#             text_color="#FFFFFF"
#         ).pack(anchor="w", pady=(0, 10))
        
#         self.note_text = ctk.CTkTextbox(
#             content,
#             height=200,
#             font=("Segoe UI", 13),
#             border_width=2,
#             border_color=action_color,
#             corner_radius=8
#         )
#         self.note_text.pack(fill=ctk.BOTH, expand=True, pady=(0, 20))
        
#         self.after(100, self._set_focus)
        
#         # Buttons frame
#         btn_frame = ctk.CTkFrame(content, fg_color="transparent")
#         btn_frame.pack(fill=ctk.X, pady=(0, 0))
        
#         def confirm():
#             admin_note = self.note_text.get("1.0", "end-1c").strip()
#             if not admin_note:
#                 messagebox.showwarning("Warning", "Please enter an admin note!")
#                 return
#             self.callback(admin_note)
#             self.destroy()
        
#         def cancel():
#             self.destroy()
        
#         # Confirm button
#         ctk.CTkButton(
#             btn_frame,
#             text="Confirm " + ("Approval" if action == "APPROVED" else "Rejection"),
#             command=confirm,
#             height=50,
#             font=("Segoe UI", 14, "bold"),
#             fg_color=action_color,
#             hover_color="#005A9E"
#         ).pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=(0, 10))
        
#         # Cancel button
#         ctk.CTkButton(
#             btn_frame,
#             text="Cancel",
#             command=cancel,
#             height=50,
#             font=("Segoe UI", 14, "bold"),
#             fg_color="#666666",
#             hover_color="#888888"
#         ).pack(side=ctk.RIGHT, fill=ctk.X, expand=True)
    
#     def _set_focus(self):
#         """Set focus to textbox after widget is rendered"""
#         self.note_text.focus_set()
#         # Bind keyboard shortcuts
#         self.note_text.bind("<Control-Return>", lambda e: self._confirm_via_keypress())
    
#     def _confirm_via_keypress(self):
#         """Handle Ctrl+Return confirmation"""
#         admin_note = self.note_text.get("1.0", "end-1c").strip()
#         if admin_note:
#             self.callback(admin_note)
#             self.destroy()


# class OtDialogs:
#     """OT request dialogs handler"""
    
#     def __init__(self, main_app):
#         self.main_app = main_app
#         self.colors = main_app.colors
    
#     def _require_login(self) -> bool:
#         """Check if user is logged in"""
#         if not self.main_app.api_client.is_authenticated():
#             messagebox.showwarning("Warning", "Please login first!")
#             return False
#         return True
    

#     def show_create_ot_dialog(self):
#         """Show dialog to create OT request with calendar picker"""
#         if not self._require_login():
#             return

#         dialog = ctk.CTkToplevel(self.main_app.root)
#         dialog.title("Create OT Request")
#         dialog.geometry("500x700")
#         dialog.configure(fg_color=self.colors['bg_dark'])
#         dialog.transient(self.main_app.root)
#         dialog.grab_set()

#         # Header
#         header = ctk.CTkFrame(dialog, fg_color=self.colors['accent_blue'], height=70)
#         header.pack(fill=ctk.X)
#         header.pack_propagate(False)
        
#         ctk.CTkLabel(
#             header,
#             text="Create Overtime Request",
#             font=("Segoe UI", 20, "bold"),
#             text_color="white"
#         ).pack(pady=18)

#         # Content
#         content = ctk.CTkFrame(dialog, fg_color=self.colors['bg_dark'])
#         content.pack(fill=ctk.BOTH, expand=True, padx=30, pady=25)

#         # OT DATE
#         ctk.CTkLabel(
#             content,
#             text="OT Date",
#             font=("Segoe UI", 14, "bold"),
#             text_color=self.colors['text_primary']
#         ).pack(anchor="w", pady=(0, 8))
        
#         date_frame = ctk.CTkFrame(content, fg_color="transparent")
#         date_frame.pack(fill=ctk.X, pady=(0, 18))
        
#         date_entry = ctk.CTkEntry(
#             date_frame,
#             placeholder_text="YYYY-MM-DD",
#             height=45,
#             font=("Segoe UI", 13),
#             border_width=2,
#             border_color=self.colors['accent_blue']
#         )
#         date_entry.pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=(0, 10))
#         date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
#         def open_calendar():
#             def set_date(selected_date):
#                 date_entry.delete(0, "end")
#                 date_entry.insert(0, selected_date)
#             CalendarPicker(dialog, callback=set_date)
        
#         ctk.CTkButton(
#             date_frame,
#             text="Calendar",
#             command=open_calendar,
#             width=100,
#             height=45,
#             font=("Segoe UI", 12, "bold"),
#             fg_color=self.colors['accent_blue'],
#             hover_color="#005A9E"
#         ).pack(side=ctk.RIGHT)

#         # HOURS
#         ctk.CTkLabel(
#             content,
#             text="Hours",
#             font=("Segoe UI", 14, "bold"),
#             text_color=self.colors['text_primary']
#         ).pack(anchor="w", pady=(0, 8))
        
#         hours_entry = ctk.CTkEntry(
#             content,
#             placeholder_text="e.g., 2.5",
#             height=45,
#             font=("Segoe UI", 13),
#             border_width=2,
#             border_color=self.colors['accent_blue']
#         )
#         hours_entry.pack(fill=ctk.X, pady=(0, 18))

#         # OT TYPE
#         ctk.CTkLabel(
#             content,
#             text="OT Type",
#             font=("Segoe UI", 14, "bold"),
#             text_color=self.colors['text_primary']
#         ).pack(anchor="w", pady=(0, 8))
        
#         display_names = list(OT_TYPE_MAPPING.values())
#         ot_type_var = ctk.StringVar(value=display_names[0])
        
#         ctk.CTkOptionMenu(
#             content,
#             values=display_names,
#             variable=ot_type_var,
#             height=45,
#             font=("Segoe UI", 13),
#             fg_color=self.colors['bg_card'],
#             button_color=self.colors['accent_blue'],
#             button_hover_color="#005A9E",
#             dropdown_font=("Segoe UI", 12)
#         ).pack(fill=ctk.X, pady=(0, 18))

#         # REASON
#         ctk.CTkLabel(
#             content,
#             text="Reason",
#             font=("Segoe UI", 14, "bold"),
#             text_color=self.colors['text_primary']
#         ).pack(anchor="w", pady=(0, 8))
        
#         reason_text = ctk.CTkTextbox(
#             content,
#             height=100,
#             font=("Segoe UI", 13),
#             border_width=2,
#             border_color=self.colors['accent_blue']
#         )
#         reason_text.pack(fill=ctk.X, pady=(0, 25))

#         # SUBMIT
#         def submit():
#             date_str = date_entry.get().strip()
#             hours_str = hours_entry.get().strip()
#             reason = reason_text.get("1.0", "end-1c").strip()
#             display_name = ot_type_var.get()
#             ot_type = DISPLAY_TO_ENUM.get(display_name, "NORMAL")
            
#             if not all([date_str, hours_str, reason]):
#                 messagebox.showwarning("Warning", "Please fill all fields!")
#                 return
            
#             try:
#                 hours_float = float(hours_str)
#                 if hours_float <= 0:
#                     messagebox.showerror("Error", "Hours must be positive!")
#                     return
                
#                 datetime.strptime(date_str, "%Y-%m-%d")
#                 self.create_ot_request(date_str, hours_float, reason, ot_type)
#                 dialog.destroy()
                
#             except ValueError as e:
#                 if "could not convert" in str(e):
#                     messagebox.showerror("Error", "Invalid hours format!")
#                 else:
#                     messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
        
#         submit_btn = ctk.CTkButton(
#             content,
#             text="Submit Request  [Enter]",
#             command=submit,
#             height=50,
#             font=("Segoe UI", 15, "bold"),
#             fg_color=self.colors['accent_blue'],
#             hover_color="#005A9E"
#         )
#         submit_btn.pack(fill=ctk.X)
        
#         date_entry.bind("<Return>", lambda e: submit())
#         hours_entry.bind("<Return>", lambda e: submit())
#         reason_text.bind("<Control-Return>", lambda e: submit())

#     def create_ot_request(self, date: str, hours: float, reason: str, ot_type: str):
#         """Create OT request via API"""
#         try:
#             date_obj = datetime.strptime(date, "%Y-%m-%d")
#             date_iso = date_obj.strftime("%Y-%m-%dT00:00:00")
            
#             result = self.main_app.api_client.create_ot_request(
#                 request_date=date_iso,
#                 request_hours=hours,
#                 reason=reason,
#                 ot_type=ot_type
#             )
            
#             if result:
#                 messagebox.showinfo(
#                     "Success",
#                     f"OT request created successfully!\n\n"
#                     f"Date: {date}\n"
#                     f"Hours: {hours}\n"
#                     f"Type: {OT_TYPE_MAPPING.get(ot_type, ot_type)}\n"
#                     f"Status: Pending approval"
#                 )
#             else:
#                 messagebox.showerror("Error", "Failed to create OT request.")
        
#         except Exception as e:
#             import traceback
#             traceback.print_exc()
#             messagebox.showerror("Error", f"Failed to create OT request:\n{str(e)}")

#     def show_my_ot_requests(self):
#         """Show my OT requests"""
#         if not self._require_login():
#             return
        
#         try:
#             ot_requests = self.main_app.api_client.get_my_ot_requests()
            
#             if not ot_requests:
#                 messagebox.showinfo("No Data", "You have no OT requests yet.")
#                 return
            
#             dialog = ctk.CTkToplevel(self.main_app.root)
#             dialog.title("My OT Requests")
#             dialog.geometry("900x600")
#             dialog.configure(fg_color=self.colors['bg_dark'])
#             dialog.transient(self.main_app.root)
#             dialog.grab_set()
            
#             # Header
#             header = ctk.CTkFrame(dialog, fg_color=self.colors['accent_blue'], height=70)
#             header.pack(fill=ctk.X)
#             header.pack_propagate(False)
            
#             ctk.CTkLabel(
#                 header,
#                 text=f"My OT Requests ({len(ot_requests)})",
#                 font=("Segoe UI", 20, "bold"),
#                 text_color="white"
#             ).pack(pady=18)
            
#             self._create_table_view(dialog, ot_requests, is_admin=False)
        
#         except Exception as e:
#             import traceback
#             traceback.print_exc()
#             messagebox.showerror("Error", f"Failed to load OT requests:\n{str(e)}")

#     def show_all_ot_requests(self, status: Optional[str] = None):
#         """Admin: Show all OT requests - TABLE VIEW with SORTING, PAGINATION & INLINE ACTIONS"""
#         if not self._require_login():
#             return
        
#         try:
#             ot_requests = self.main_app.api_client.get_all_ot_requests(status=status)
            
#             if not ot_requests:
#                 messagebox.showinfo("No Data", "No OT requests found.")
#                 return
            
#             dialog = ctk.CTkToplevel(self.main_app.root)
#             dialog.title("Admin - All OT Requests")
#             dialog.configure(fg_color=self.colors['bg_dark'])
#             dialog.transient(self.main_app.root)
#             dialog.grab_set()
            
#             self.admin_dialog = dialog
            
#             # Header
#             header = ctk.CTkFrame(dialog, fg_color=self.colors['accent_blue'], height=70)
#             header.pack(fill=ctk.X)
#             header.pack_propagate(False)
            
#             ctk.CTkLabel(
#                 header,
#                 text=f"Admin: All OT Requests ({len(ot_requests)})",
#                 font=("Segoe UI", 20, "bold"),
#                 text_color="white"
#             ).pack(pady=18)
            
#             self._create_table_view(dialog, ot_requests, is_admin=True)
        
#         except Exception as e:
#             import traceback
#             traceback.print_exc()
#             messagebox.showerror("Error", f"Failed to load OT requests:\n{str(e)}")
#     def approve_ot_request(self, ot_id: int, parent_dialog):
#         """Approve OT request"""
#         try:
#             print(f"🔄 Approving OT request #{ot_id}...")
            
#             result = self.main_app.api_client.update_ot_request_status(ot_id, "APPROVED")
            
#             if result:
#                 messagebox.showinfo("Success", f"✓ OT request #{ot_id} approved!")
#                 parent_dialog.destroy()
#                 self.show_all_ot_requests()  # Refresh
#             else:
#                 # ✅ CHECK API CLIENT LOGS
#                 messagebox.showerror(
#                     "Error", 
#                     f"❌ Failed to approve OT request #{ot_id}\n\n"
#                     f"Please check console logs for details."
#                 )
#         except Exception as e:
#             import traceback
#             traceback.print_exc()
#             messagebox.showerror("Error", f"Exception: {str(e)}")

#     def reject_ot_request(self, ot_id: int, parent_dialog):
#         """Reject OT request"""
#         try:
#             print(f"🔄 Rejecting OT request #{ot_id}...")
            
#             result = self.main_app.api_client.update_ot_request_status(ot_id, "REJECTED")
            
#             if result:
#                 messagebox.showinfo("Success", f"✓ OT request #{ot_id} rejected!")
#                 parent_dialog.destroy()
#                 self.show_all_ot_requests()  # Refresh
#             else:
#                 messagebox.showerror(
#                     "Error", 
#                     f"❌ Failed to reject OT request #{ot_id}\n\n"
#                     f"Please check console logs for details."
#                 )
#         except Exception as e:
#             import traceback
#             traceback.print_exc()
#             messagebox.showerror("Error", f"Exception: {str(e)}")
            
#     def _create_table_view(self, parent, ot_requests: list, is_admin: bool = True):
#         """Create table view with inline action buttons (Approve/Reject) next to Status - Enlarged UI"""
#         # Store data for pagination
#         table_data = {
#             'all_requests': ot_requests,
#             'current_page': 0,
#             'items_per_page': 10,
#             'sort_column': 'requestDate',
#             'sort_reverse': True,
#             'scrollable_frame': None,
#             'parent_dialog': parent,
#             'all_ot_requests': ot_requests
#         }
        
#         if is_admin:
#             parent.geometry("1500x950")
#         else:
#             parent.geometry("1000x650")
        
#         # Main container
#         container = ctk.CTkFrame(parent, fg_color=self.colors['bg_dark'])
#         container.pack(fill=ctk.BOTH, expand=True, padx=20, pady=20)
        
#         # Search/Filter bar - Enlarged with bigger fonts
#         search_frame = ctk.CTkFrame(container, fg_color="transparent")
#         search_frame.pack(fill=ctk.X, pady=(0, 15))
        
#         ctk.CTkLabel(
#             search_frame,
#             text="Search:",
#             font=("Segoe UI", 14, "bold"),
#             text_color=self.colors['text_primary']
#         ).pack(side=ctk.LEFT, padx=(0, 12))
        
#         search_var = ctk.StringVar()
#         search_entry = ctk.CTkEntry(
#             search_frame,
#             placeholder_text="Search by employee name...",
#             textvariable=search_var,
#             height=40,
#             font=("Segoe UI", 13),
#             border_width=2,
#             border_color=self.colors['accent_blue'],
#             width=350
#         )
#         search_entry.pack(side=ctk.LEFT, fill=ctk.X, expand=True, padx=(0, 15))
        
#         # Filter by status
#         ctk.CTkLabel(
#             search_frame,
#             text="Status:",
#             font=("Segoe UI", 14, "bold"),
#             text_color=self.colors['text_primary']
#         ).pack(side=ctk.LEFT, padx=(0, 12))
        
#         status_var = ctk.StringVar(value="ALL")
#         status_menu = ctk.CTkOptionMenu(
#             search_frame,
#             values=["ALL", "PENDING", "APPROVED", "REJECTED"],
#             variable=status_var,
#             height=40,
#             width=140,
#             font=("Segoe UI", 13),
#             fg_color=self.colors['bg_card'],
#             button_color=self.colors['accent_blue']
#         )
#         status_menu.pack(side=ctk.LEFT, padx=(0, 15))
        
#         # Apply filter button
#         ctk.CTkButton(
#             search_frame,
#             text="Apply Filter",
#             command=lambda: self._refresh_table(table_data, search_var.get(), status_var.get(), is_admin, page_info_label),
#             width=120,
#             height=40,
#             font=("Segoe UI", 12, "bold"),
#             fg_color="#4CAF50",
#             hover_color="#388E3C"
#         ).pack(side=ctk.LEFT, padx=(0, 15))
        
#         header_frame = ctk.CTkFrame(container, fg_color=self.colors['accent_blue'], height=55)
#         header_frame.pack(fill=ctk.X, pady=(0, 5))
#         header_frame.pack_propagate(False)
        
#         if is_admin:
#             headers = ["Employee", "Date", "Hours", "Type", "Reason", "Status", "Action"]
#             widths = [160, 130, 110, 150, 400, 130, 240]
#         else:
#             headers = ["Date", "Hours", "Type", "Reason", "Status"]
#             widths = [130, 110, 150, 450, 130]
        
#         for header, width in zip(headers, widths):
#             ctk.CTkLabel(
#                 header_frame,
#                 text=header,
#                 font=("Segoe UI", 14, "bold"),
#                 text_color="white",
#                 width=width
#             ).pack(side=ctk.LEFT, padx=12, pady=12)
        
#         table_container = ctk.CTkFrame(container, fg_color=self.colors['bg_card'])
#         table_container.pack(fill=ctk.BOTH, expand=True, pady=(0, 15))
        
#         # Create scrollable frame for rows
#         scrollable_frame = ctk.CTkScrollableFrame(
#             table_container,
#             fg_color=self.colors['bg_card'],
#             label_text="",
            
#         )
#         scrollable_frame.pack(fill=ctk.BOTH, expand=True, padx=0, pady=0)
#         table_data['scrollable_frame'] = scrollable_frame
        
#         # Pagination and controls frame
#         controls_frame = ctk.CTkFrame(container, fg_color="transparent")
#         controls_frame.pack(fill=ctk.X, pady=(0, 5))
        
#         # Pagination info - Larger font
#         page_info_label = ctk.CTkLabel(
#             controls_frame,
#             text="",
#             font=("Segoe UI", 13, "bold"),
#             text_color=self.colors['text_secondary']
#         )
#         page_info_label.pack(side=ctk.LEFT, padx=(0, 25))
        
#         # Pagination buttons - Larger buttons
#         nav_buttons = [
#             ("<< First", lambda: self._go_to_page(0, table_data, search_var.get(), status_var.get(), is_admin, page_info_label)),
#             ("< Prev", lambda: self._go_to_page(table_data['current_page'] - 1, table_data, search_var.get(), status_var.get(), is_admin, page_info_label)),
#             ("Next >", lambda: self._go_to_page(table_data['current_page'] + 1, table_data, search_var.get(), status_var.get(), is_admin, page_info_label)),
#             ("Last >>", lambda: self._go_to_page(999, table_data, search_var.get(), status_var.get(), is_admin, page_info_label))
#         ]
        
#         for text, cmd in nav_buttons:
#             ctk.CTkButton(
#                 controls_frame,
#                 text=text,
#                 command=cmd,
#                 width=110,
#                 height=40,
#                 font=("Segoe UI", 12, "bold"),
#                 fg_color=self.colors['accent_blue'],
#                 hover_color="#005A9E"
#             ).pack(side=ctk.LEFT, padx=4)
        
#         # Load initial data
#         self._load_table_data_custom(table_data, search_var.get(), status_var.get(), is_admin, page_info_label)

#     def _load_table_data_custom(self, table_data: dict, search_text: str = "", status_filter: str = "ALL", is_admin: bool = True, page_label=None):
#         """Load and display custom table rows with inline Approve/Reject buttons"""
#         scrollable_frame = table_data['scrollable_frame']
#         all_requests = table_data['all_requests']

#         # Clear existing rows
#         for widget in scrollable_frame.winfo_children():
#             widget.destroy()

#         # Filter data
#         filtered = all_requests
#         if search_text.strip():
#             filtered = [ot for ot in filtered if search_text.lower() in ot.get('requesterFullName', '').lower()]
#         if status_filter != "ALL":
#             filtered = [ot for ot in filtered if ot.get('status') == status_filter]

#         # Sort data
#         sort_col = table_data.get('sort_column', 'requestDate')
#         sort_reverse = table_data.get('sort_reverse', True)
#         filtered = sorted(filtered, key=lambda x: str(x.get(sort_col, '')), reverse=sort_reverse)

#         # Pagination
#         items_per_page = table_data['items_per_page']
#         total_items = len(filtered)
#         total_pages = (total_items + items_per_page - 1) // items_per_page
#         current_page = min(table_data['current_page'], max(0, total_pages - 1))
#         table_data['current_page'] = current_page

#         start_idx = current_page * items_per_page
#         end_idx = start_idx + items_per_page
#         page_data = filtered[start_idx:end_idx]

#         for idx, ot in enumerate(page_data):
#             row_frame = ctk.CTkFrame(scrollable_frame, fg_color=self.colors['bg_dark'] if idx % 2 == 0 else "#252525", height=65)
#             row_frame.pack(fill=ctk.X, pady=4, padx=0)
#             row_frame.pack_propagate(False)

#             # Format data
#             date_str = ot.get('requestDate', 'N/A')
#             if 'T' in date_str:
#                 date_str = date_str.split('T')[0]

#             hours = ot.get('requestHours', 0)
#             ot_type = OT_TYPE_MAPPING.get(ot.get('otType', 'NORMAL'), 'Unknown')
#             reason = ot.get('reason', 'N/A')[:60]  # truncate long reasons
#             status = ot.get('status', 'PENDING')

#             # Employee name
#             if is_admin:
#                 ctk.CTkLabel(
#                     row_frame,
#                     text=ot.get('requesterFullName', 'Unknown'),
#                     font=("Segoe UI", 13),
#                     text_color=self.colors['text_primary'],
#                     width=160,
#                     anchor="w"
#                 ).pack(side=ctk.LEFT, padx=12, pady=12)

#             # Date
#             ctk.CTkLabel(
#                 row_frame,
#                 text=date_str,
#                 font=("Segoe UI", 13),
#                 text_color=self.colors['text_primary'],
#                 width=130,
#                 anchor="w"
#             ).pack(side=ctk.LEFT, padx=12, pady=12)

#             # Hours
#             ctk.CTkLabel(
#                 row_frame,
#                 text=str(hours),
#                 font=("Segoe UI", 13),
#                 text_color=self.colors['text_primary'],
#                 width=110,
#                 anchor="center"
#             ).pack(side=ctk.LEFT, padx=12, pady=12)

#             # OT Type
#             ctk.CTkLabel(
#                 row_frame,
#                 text=ot_type,
#                 font=("Segoe UI", 13),
#                 text_color=self.colors['text_primary'],
#                 width=150,
#                 anchor="w"
#             ).pack(side=ctk.LEFT, padx=12, pady=12)

#             # Reason
#             ctk.CTkLabel(
#                 row_frame,
#                 text=reason,
#                 font=("Segoe UI", 13),
#                 text_color=self.colors['text_secondary'],
#                 width=400,
#                 anchor="w"
#             ).pack(side=ctk.LEFT, padx=12, pady=12)

#             # Status
#             status_color = STATUS_COLORS.get(status, '#FF9800')
#             ctk.CTkLabel(
#                 row_frame,
#                 text=status,
#                 font=("Segoe UI", 13, "bold"),
#                 text_color=status_color,
#                 width=130,
#                 anchor="center"
#             ).pack(side=ctk.LEFT, padx=12, pady=12)

#             # Admin actions
#             if is_admin:
#                 action_frame = ctk.CTkFrame(row_frame, fg_color="transparent")
#                 action_frame.pack(side=ctk.LEFT, padx=8, pady=8)

#                 # Lấy OT ID an toàn
#                 ot_id_keys = ['requestId', 'id', 'otRequestId']
#                 ot_id = None
#                 for key in ot_id_keys:
#                     if key in ot:
#                         ot_id = ot[key]
#                         break

#                 if ot_id is not None:
#                     ctk.CTkButton(
#                         action_frame,
#                         text="Approve",
#                         command=lambda id=ot_id, data=ot: self._quick_approve(id, data, table_data, search_text, status_filter, is_admin, page_label),
#                         width=110,
#                         height=38,
#                         font=("Segoe UI", 12, "bold"),
#                         fg_color="#4CAF50",
#                         hover_color="#388E3C"
#                     ).pack(side=ctk.LEFT, padx=3)

#                     ctk.CTkButton(
#                         action_frame,
#                         text="Reject",
#                         command=lambda id=ot_id, data=ot: self._quick_reject(id, data, table_data, search_text, status_filter, is_admin, page_label),
#                         width=110,
#                         height=38,
#                         font=("Segoe UI", 12, "bold"),
#                         fg_color="#F44336",
#                         hover_color="#D32F2F"
#                     ).pack(side=ctk.LEFT, padx=3)
#                 else:
#                     ctk.CTkLabel(
#                         action_frame,
#                         text="ID missing",
#                         font=("Segoe UI", 12, "bold"),
#                         text_color="#FF9800"
#                     ).pack(side=ctk.LEFT, padx=3)

#         # Update pagination label
#         if page_label:
#             page_label.configure(text=f"Page {current_page + 1}/{max(1, total_pages)} | Total: {total_items} records | {items_per_page} items per page")


#     def _refresh_table(self, table_data: dict, search_text: str, status_filter: str, is_admin: bool, page_label):
#         """Refresh table with current filters"""
#         self._load_table_data_custom(table_data, search_text, status_filter, is_admin, page_label)

#     def _go_to_page(self, page_num: int, table_data: dict, search_text: str = "", status_filter: str = "ALL", is_admin: bool = True, page_label = None):
#         """Navigate to specific page"""
#         total_items = len(table_data.get('all_requests', []))
#         items_per_page = table_data['items_per_page']
#         total_pages = (total_items + items_per_page - 1) // items_per_page if items_per_page > 0 else 1

#         if page_num == 999:  # Special case for "Last >>"
#             table_data['current_page'] = max(0, total_pages - 1)
#         else:
#             table_data['current_page'] = max(0, min(page_num, total_pages - 1))
        
#         self._load_table_data_custom(table_data, search_text, status_filter, is_admin, page_label)

#     def _quick_approve(self, ot_id: int, ot_data: dict, table_data: dict, search_text: str, status_filter: str, is_admin: bool, page_label):
#         """Quick approve with admin note dialog"""
#         def submit_approval(admin_note):
#             try:
#                 result = self.main_app.api_client.update_ot_request_status(
#                     ot_id, 
#                     "APPROVED",
#                     admin_note=admin_note
#                 )

#                 if result:
#                     messagebox.showinfo("Success", f"OT request #{ot_id} approved!")
#                     # Refresh the table data
#                     updated_requests = self.main_app.api_client.get_all_ot_requests()
#                     table_data['all_requests'] = updated_requests
#                     self._load_table_data_custom(table_data, search_text, status_filter, is_admin, page_label)
#                 else:
#                     messagebox.showerror("Error", f"Failed to approve OT request #{ot_id}")
#             except Exception as e:
#                 import traceback
#                 traceback.print_exc()
#                 messagebox.showerror("Error", f"Exception while approving OT request #{ot_id}:\n{str(e)}")
        
#         AdminNoteDialog(self.main_app.root, ot_data, "APPROVED", submit_approval)

#     def _quick_reject(self, ot_id: int, ot_data: dict, table_data: dict, search_text: str, status_filter: str, is_admin: bool, page_label):
#         """Quick reject with admin note dialog"""
#         def submit_rejection(admin_note):
#             try:
#                 result = self.main_app.api_client.update_ot_request_status(
#                     ot_id, 
#                     "REJECTED",
#                     admin_note=admin_note
#                 )

#                 if result:
#                     messagebox.showinfo("Success", f"OT request #{ot_id} rejected!")
#                     # Refresh the table data
#                     updated_requests = self.main_app.api_client.get_all_ot_requests()
#                     table_data['all_requests'] = updated_requests
#                     self._load_table_data_custom(table_data, search_text, status_filter, is_admin, page_label)
#                 else:
#                     messagebox.showerror("Error", f"Failed to reject OT request #{ot_id}")
#             except Exception as e:
#                 import traceback
#                 traceback.print_exc()
#                 messagebox.showerror("Error", f"Exception while rejecting OT request #{ot_id}:\n{str(e)}")
        
#         AdminNoteDialog(self.main_app.root, ot_data, "REJECTED", submit_rejection)


# __all__ = ['OtDialogs', 'CalendarPicker', 'AdminNoteDialog']
