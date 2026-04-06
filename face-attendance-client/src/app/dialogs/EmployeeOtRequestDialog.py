"""Employee OT Request Dialog - Beautiful & Intuitive UI"""

import customtkinter as ctk
from tkinter import messagebox
import threading
from datetime import date
from typing import Dict, Any
from .modern_datepicker import ModernDatePicker


class EmployeeOtRequestDialog:
    """Employee Dialog to submit overtime request with enhanced UX."""
    
    def __init__(self, parent, api_client, colors):
        self.api_client = api_client
        self.colors = colors
        
        # Window Setup
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Request Overtime")
        self.dialog.geometry("620x750")
        self.dialog.resizable(False, False)
        
        # Color scheme
        self.bg_dark = "#0f172a"
        self.bg_card = "#1e293b"
        self.input_bg = "#334155"
        self.text_primary = "#ffffff"
        self.text_secondary = "#cbd5e1"
        self.border_color = "#475569"
        self.accent_blue = "#3b82f6"
        self.accent_green = "#10b981"
        self.status_warning = "#f59e0b"
        
        self.dialog.configure(fg_color=self.bg_dark)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center window
        self.dialog.update_idletasks()
        try:
            x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
            y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
            self.dialog.geometry(f"+{x}+{y}")
        except: pass
        
        self.setup_ui()
    
    def setup_ui(self):
        # ==================== HEADER ====================
        header = ctk.CTkFrame(self.dialog, fg_color=self.bg_card, height=90, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(fill="both", expand=True, padx=30, pady=(18, 12))
        
        ctk.CTkLabel(title_frame, text=" Request Overtime", 
                    font=("Segoe UI", 18, "bold"), 
                    text_color=self.text_primary).pack(anchor="w", pady=(0, 5))
        
        ctk.CTkLabel(title_frame, text="Provide full details for admin approval", 
                    font=("Segoe UI", 11), 
                    text_color=self.text_secondary).pack(anchor="w", pady=(0, 0))
        
        # Accent line
        ctk.CTkFrame(self.dialog, height=2, fg_color=self.accent_blue).pack(fill="x")
        
        # ==================== MAIN CONTENT ====================
        main_card = ctk.CTkFrame(self.dialog, fg_color="transparent")
        main_card.pack(fill="both", expand=True, padx=30, pady=25)
        
        # ───────────── 1. Work Date Field ─────────────
        ctk.CTkLabel(main_card, text=" Work Date", anchor="w", 
                    text_color=self.text_primary, font=("Segoe UI", 12, "bold")).pack(fill="x", pady=(0, 8))
        
        date_frame = ctk.CTkFrame(main_card, fg_color="transparent")
        date_frame.pack(fill="x", pady=(0, 20))
        date_frame.columnconfigure(0, weight=1) 
        
        self.date_entry = ctk.CTkEntry(date_frame, height=45, 
                                      fg_color=self.input_bg,
                                      border_color=self.border_color, 
                                      border_width=2,
                                      text_color=self.text_primary, 
                                      placeholder_text="YYYY-MM-DD",
                                      placeholder_text_color=self.text_secondary,
                                      corner_radius=8,
                                      font=("Segoe UI", 12))
        self.date_entry.grid(row=0, column=0, sticky="ew")
        self.date_entry.insert(0, date.today().strftime("%Y-%m-%d"))

        calendar_btn = ctk.CTkButton(date_frame, text="📆 Calendar", width=100, height=45,
                                     fg_color=self.accent_blue, 
                                     hover_color="#2563eb",
                                     corner_radius=8, 
                                     font=("Segoe UI", 11, "bold"),
                                     command=self._open_date_picker)
        calendar_btn.grid(row=0, column=1, padx=(10, 0))
        
        # ───────────── 2. Hours Requested Field ─────────────
        ctk.CTkLabel(main_card, text=" Hours Requested", anchor="w", 
                    text_color=self.text_primary, font=("Segoe UI", 12, "bold")).pack(fill="x", pady=(0, 8))
        
        hours_frame = ctk.CTkFrame(main_card, fg_color="transparent")
        hours_frame.pack(fill="x", pady=(0, 20))
        
        self.hours_entry = ctk.CTkEntry(hours_frame, height=45, 
                                       placeholder_text="2.5",
                                       fg_color=self.input_bg, 
                                       border_color=self.border_color,
                                       border_width=2, 
                                       text_color=self.text_primary, 
                                       placeholder_text_color=self.text_secondary,
                                       corner_radius=8,
                                       font=("Segoe UI", 12))
        self.hours_entry.pack(fill="x")
        
        ctk.CTkLabel(hours_frame, text="Range: 0.5 - 8.0 hours", 
                    text_color=self.text_secondary, 
                    font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 0))
        
        # ───────────── 3. Detailed Reason Field ─────────────
        ctk.CTkLabel(main_card, text="📝 Reason for Overtime", anchor="w", 
                    text_color=self.text_primary, font=("Segoe UI", 12, "bold")).pack(fill="x", pady=(0, 8))
        
        self.reason_textbox = ctk.CTkTextbox(main_card, height=120, 
                                            fg_color=self.input_bg,
                                            border_color=self.border_color, 
                                            border_width=2,
                                            text_color=self.text_primary, 
                                            corner_radius=8,
                                            font=("Segoe UI", 11))
        self.reason_textbox.pack(fill="x", pady=(0, 10))
        
        ctk.CTkLabel(main_card, text="Min. 15 characters - be specific", 
                    text_color=self.text_secondary, 
                    font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 25))
        
        # ───────────── 4. Important Notice ─────────────
        notice_frame = ctk.CTkFrame(main_card, fg_color=self.accent_blue, corner_radius=8)
        notice_frame.pack(fill="x", pady=(0, 25))
        
        ctk.CTkLabel(notice_frame, text="ℹ️  Pending approval from admin. Check history for status.", 
                    text_color="#ffffff", 
                    font=("Segoe UI", 10),
                    wraplength=400).pack(fill="both", expand=True, padx=15, pady=12)
        
        # ───────────── 5. Action Buttons ─────────────
        btn_frame = ctk.CTkFrame(main_card, fg_color="transparent")
        btn_frame.pack(fill="both", expand=False, pady=(10, 0))
        
        # Cancel button (left)
        cancel_btn = ctk.CTkButton(
            btn_frame, text="✕ Cancel", height=56,
            fg_color="#6b7280", hover_color="#4b5563",
            text_color="#ffffff", font=("Segoe UI", 13, "bold"),
            corner_radius=10, command=self.dialog.destroy
        )
        cancel_btn.pack(side="right", fill="x", padx=(10, 0), expand=True)
        
        # Submit button (right) - more prominent
        self.submit_btn = ctk.CTkButton(
            btn_frame, text=" Submit Request", height=56,
            fg_color=self.accent_green, hover_color="#059669",
            text_color="#ffffff", font=("Segoe UI", 13, "bold"),
            corner_radius=10, command=self._handle_submit
        )
        self.submit_btn.pack(side="left", fill="x", padx=(0, 10), expand=True)

    def _open_date_picker(self):
        def date_callback(selected_date_str):
            self.date_entry.delete(0, ctk.END)
            self.date_entry.insert(0, selected_date_str)
            
        ModernDatePicker(self.dialog, date_callback, colors=self.colors)

    def _validate_inputs(self, date_str, hours_str, reason):
        try:
            date.fromisoformat(date_str)
        except ValueError:
            return "Invalid date format. Please use YYYY-MM-DD."

        try:
            hours = float(hours_str)
            if hours < 0.5 or hours > 8:
                return "OT hours must be between 0.5 and 8.0 hours."
        except ValueError:
            return "Invalid hours input. Please enter a number."

        if len(reason) < 15:
            return "Reason must be detailed (minimum 15 characters)."
            
        return None 

    def _handle_submit(self):
        date_str = self.date_entry.get().strip()
        hours_str = self.hours_entry.get().strip()
        reason = self.reason_textbox.get("1.0", "end-1c").strip()
        
        validation_error = self._validate_inputs(date_str, hours_str, reason)
        
        if validation_error:
            messagebox.showwarning("Data Error", validation_error)
            return

        self.submit_btn.configure(state="disabled", text="Submitting...")
        threading.Thread(target=self._send_ot_request_thread, 
                          args=(date_str, float(hours_str), reason), 
                          daemon=True).start()

    def _send_ot_request_thread(self, date_str: str, hours: float, reason: str):
        result = self.api_client.submit_ot_request(date_str, hours, reason)
        self.dialog.after(0, lambda: self._show_result_and_cleanup(result))
        
    def _show_result_and_cleanup(self, result: Dict[str, Any]):
        self.submit_btn.configure(state="normal", text="Submit Request")

        if result and result.get('success'):
            messagebox.showinfo("Success", result.get('message', "OT request submitted successfully."))
            self.dialog.destroy() 
        else:
            error_msg = result.get('error', 'Unknown error from server.')
            if "already exists" in error_msg:
                messagebox.showerror("Business Error", "An OT request already exists for this date. Please check history.")
            else:
                messagebox.showerror("Failed", f"Submission failed: {error_msg}")


def show_employee_ot_request_dialog(parent, api_client, colors):
    EmployeeOtRequestDialog(parent, api_client, colors)
