"""Employee OT History Dialog - Modern Clean UI"""

import customtkinter as ctk
from tkinter import messagebox
import threading
from typing import Dict, Any, List

class EmployeeOtHistoryDialog(ctk.CTkToplevel):
    """Dialog for Employee to view their own OT request history."""
    
    def __init__(self, parent, api_client, colors): 
        super().__init__(parent)
        
        self.api_client = api_client
        self.colors = colors
        
        self.bg_color = "#1a1f2e"
        self.card_color = "#2a3142"
        self.text_primary = "#f1f5f9"
        self.text_secondary = "#94a3b8"
        self.accent_blue = "#4a9eff"
        self.accent_green = "#4ade80"
        self.accent_red = "#f87171"
        
        self.title("Personal Overtime Request History")
        self.geometry("1050x580")
        self.configure(fg_color=self.bg_color)
        
        self.transient(parent)
        self.grab_set()
        
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        self.header_frame = ctk.CTkFrame(self, fg_color=self.card_color, height=55, corner_radius=0)
        self.header_frame.pack(fill="x")
        self.header_frame.pack_propagate(False)
        
        title_lbl = ctk.CTkLabel(
            self.header_frame, 
            text="YOUR OT REQUEST HISTORY",
            font=("Segoe UI", 15, "bold"),
            text_color=self.text_primary
        )
        title_lbl.pack(side="left", padx=25, pady=15)
        
        refresh_btn = ctk.CTkButton(
            self.header_frame, 
            text="Reload",
            width=90, height=32,
            command=self._load_data,
            fg_color=self.accent_blue,
            hover_color="#3b8de8",
            corner_radius=6
        )
        refresh_btn.pack(side="right", padx=20)
        
        # Accent line
        ctk.CTkFrame(self, height=3, fg_color=self.accent_blue).pack(fill="x")

        # Table Header
        self.cols_frame = ctk.CTkFrame(self, height=45, fg_color=self.card_color)
        self.cols_frame.pack(fill="x", padx=20, pady=(15, 0))
        
        columns = [
            ("Request Date", 120), 
            ("Hours", 80), 
            ("Status", 110), 
            ("Reason", 240), 
            ("Admin Note", 240),
            ("Action", 90)
        ]
        
        for col_name, width in columns:
            lbl = ctk.CTkLabel(
                self.cols_frame, 
                text=col_name, 
                width=width, 
                anchor="w",
                font=("Segoe UI", 11, "bold"),
                text_color=self.text_secondary
            )
            lbl.pack(side="left", padx=8, pady=10)

        # Scrollable List
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color=self.bg_color)
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)

    def _load_data(self):
        for widget in self.scroll_frame.winfo_children():
             widget.destroy()
        loading_lbl = ctk.CTkLabel(self.scroll_frame, text="Loading OT request history...", 
                                  text_color=self.text_secondary)
        loading_lbl.pack(pady=30)
        
        threading.Thread(target=self._fetch_and_display, daemon=True).start()

    def _fetch_and_display(self):
        try:
            requests_list = self.api_client.get_my_ot_requests()
            self.after(0, lambda: self._render_rows(requests_list))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("API Error", f"Failed to load OT history: {e}"))
            self.after(0, lambda: self._render_rows([])) 

    def _render_rows(self, requests_list: List[Dict[str, Any]]):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not requests_list:
            ctk.CTkLabel(self.scroll_frame, text="You have not submitted any OT requests.",
                        text_color=self.text_secondary, font=("Segoe UI", 12)).pack(pady=50)
            return

        for req in requests_list:
            self._create_row(req)

    def _create_read_only_entry(self, parent, text, width, color=None):
        if color is None:
            color = self.text_primary
        entry = ctk.CTkEntry(
            parent, 
            width=width, 
            height=28, 
            fg_color="transparent", 
            border_width=0, 
            text_color=color,
            font=("Segoe UI", 11)
        )
        entry.insert(0, str(text))
        entry.configure(state='readonly')
        entry.pack(side="left", padx=8)
        return entry

    def _create_row(self, req: Dict[str, Any]):
        row_frame = ctk.CTkFrame(self.scroll_frame, fg_color="transparent", height=40)
        row_frame.pack(fill="x", pady=3)
        
        req_id = req.get('id')
        req_date = req.get('requestDate', 'N/A')
        hours = req.get('hoursRequested', 0.0)
        status = req.get('status', 'N/A')
        reason = req.get('reason', '')
        
        review_note = req.get('reviewNote')
        approver = req.get('approverName')
        
        if review_note:
            admin_note = f"{review_note} (by {approver})" if approver else review_note
        elif status == 'PENDING':
            admin_note = "Awaiting review..."
        else:
            admin_note = "N/A"
            
        status_color = {
            'APPROVED': self.accent_green,
            'REJECTED': self.accent_red,
            'PENDING': "#fbbf24",
            'CANCELED': self.text_secondary
        }.get(status, self.text_secondary)
        
        self._create_read_only_entry(row_frame, req_date, width=120)
        self._create_read_only_entry(row_frame, f"{hours}h", width=80)
        
        ctk.CTkLabel(
            row_frame, 
            text=status, 
            width=110, 
            anchor="w", 
            text_color=status_color, 
            font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=8)
        
        display_reason = reason[:28] + "..." if len(reason) > 28 else reason
        self._create_read_only_entry(row_frame, display_reason, width=240)
        
        display_note = admin_note[:28] + "..." if len(admin_note) > 28 else admin_note
        self._create_read_only_entry(row_frame, display_note, width=240, color=self.text_secondary)
        
        action_frame = ctk.CTkFrame(row_frame, width=90, fg_color="transparent")
        action_frame.pack(side="left", padx=8)
        
        if status == 'PENDING':
            cancel_btn = ctk.CTkButton(
                action_frame, 
                text="Cancel", 
                width=75, 
                height=28,
                fg_color=self.accent_red,
                hover_color="#ef4444",
                corner_radius=6,
                font=("Segoe UI", 10),
                command=lambda id=req_id, frame=row_frame: self._handle_cancel(id, frame)
            )
            cancel_btn.pack()
        else:
             ctk.CTkLabel(action_frame, text="--", width=75, text_color=self.text_secondary).pack()

        separator = ctk.CTkFrame(self.scroll_frame, height=1, fg_color=self.card_color)
        separator.pack(fill='x', pady=3)
        
    def _handle_cancel(self, request_id, row_frame):
        if messagebox.askyesno("Confirm Cancellation", f"Are you sure you want to cancel OT request ID {request_id}?"):
            threading.Thread(target=self._execute_cancel, args=(request_id, row_frame), daemon=True).start()

    def _execute_cancel(self, request_id, row_frame):
        result = self.api_client.cancel_ot_request(request_id)
        self.after(0, lambda: self._process_cancel_result(result, row_frame))

    def _process_cancel_result(self, result, row_frame):
        if result and result.get('success'):
            messagebox.showinfo("Success", result.get('message'))
            self._load_data()
        else:
            error_msg = result.get('error', 'Unknown error.')
            messagebox.showerror("Cancellation Failed", f"Failed to cancel request: {error_msg}")


def show_employee_ot_history_dialog(parent, api_client, colors):
    EmployeeOtHistoryDialog(parent, api_client, colors)
