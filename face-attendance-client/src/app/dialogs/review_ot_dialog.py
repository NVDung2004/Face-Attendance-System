"""Review OT Dialog - Tabbed UI for Admin (Pending vs History) - FINAL ENHANCED LOGIC"""

import customtkinter as ctk
from tkinter import messagebox
import datetime
from datetime import date
import threading
from typing import Dict, Any, List, Optional
import time 

# =========================================================================
# 1. CUSTOM REVIEW DIALOG (Popup cho Reject/Re-review) - IMPROVED UI
# =========================================================================

class OtReviewCustomDialog(ctk.CTkToplevel):
    """Beautiful custom dialog for admin OT approval/rejection with enhanced UX."""
    
    def __init__(self, parent, current_status, colors, action_type="Review"):
        super().__init__(parent)
        self.colors = colors
        self.transient(parent)
        self.grab_set()
        self.resizable(False, False)
        self.result = None 
        
        # Color scheme
        self.bg_dark = "#0f172a"
        self.bg_card = "#1e293b"
        self.input_bg = "#334155"
        self.text_primary = "#ffffff"
        self.text_secondary = "#cbd5e1"
        self.border_color = "#475569"
        self.accent_green = "#10b981"
        self.accent_red = "#ef4444"
        self.accent_blue = "#3b82f6"
        
        self.title(f"{' Approve' if action_type == 'Review' else '✕ Reject'} OT Request")
        self.configure(fg_color=self.bg_dark)
        self.geometry("600x580")
        
        # ==================== HEADER ====================
        header_frame = ctk.CTkFrame(self, fg_color=self.bg_card, height=90, corner_radius=0)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        title_text = f"{' Approve' if action_type == 'Review' else '✕ Reject'} Overtime Request"
        title_icon = "" if action_type == "Review" else "✕"
        
        ctk.CTkLabel(header_frame, text=f"{title_icon} {title_text}", 
                     font=("Segoe UI", 16, "bold"), 
                     text_color=self.accent_green if action_type == "Review" else self.accent_red).pack(anchor="w", padx=30, pady=(18, 5))
        
        if action_type == "Re-review":
            ctk.CTkLabel(header_frame, text=f"Current Status: {current_status}", 
                         font=("Segoe UI", 11), 
                         text_color=self.text_secondary).pack(anchor="w", padx=30, pady=(0, 12))
        
        # ==================== MAIN CONTENT ====================
        main_frame = ctk.CTkFrame(self, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=25)
        
        # ───────────── Status Selection ─────────────
        ctk.CTkLabel(main_frame, text=" Decision", anchor="w", 
                     font=("Segoe UI", 12, "bold"), 
                     text_color=self.text_primary).pack(fill="x", pady=(0, 8))
        
        options = ["APPROVED", "REJECTED"]
        initial_value = "REJECTED" if action_type == "Reject" else "APPROVED"
        self.status_var = ctk.StringVar(value=initial_value)
        
        self.status_dropdown = ctk.CTkOptionMenu(main_frame, 
                                                 variable=self.status_var, 
                                                 values=options,
                                                 height=45,
                                                 font=("Segoe UI", 12),
                                                 fg_color=self.input_bg, 
                                                 button_color=self.accent_green if action_type == "Review" else self.accent_red, 
                                                 button_hover_color="#059669" if action_type == "Review" else "#dc2626",
                                                 dropdown_fg_color=self.bg_card, 
                                                 dropdown_text_color=self.text_primary,
                                                 corner_radius=8) 
        self.status_dropdown.pack(fill="x", pady=(0, 20))
        
        if action_type == "Reject":
             self.status_var.set("REJECTED")
             self.status_dropdown.configure(state="disabled", values=["REJECTED"])

        # ───────────── Admin Note ─────────────
        note_label = f"💬 {'Approval' if action_type == 'Review' else 'Rejection'} Note"
        min_chars_text = "(min 10 chars for Rejection)" if action_type == "Reject" else "(optional)"
        
        ctk.CTkLabel(main_frame, text=note_label, anchor="w", 
                     font=("Segoe UI", 12, "bold"), 
                     text_color=self.text_primary).pack(fill="x", pady=(0, 5))
        
        ctk.CTkLabel(main_frame, text=min_chars_text, anchor="w", 
                     font=("Segoe UI", 10), 
                     text_color=self.text_secondary).pack(fill="x", pady=(0, 8))
        
        self.note_textbox = ctk.CTkTextbox(main_frame, height=150, 
                                             font=("Segoe UI", 11),
                                             fg_color=self.input_bg, 
                                             text_color=self.text_primary,
                                             border_width=2, 
                                             border_color=self.border_color,
                                             corner_radius=8)
        self.note_textbox.pack(fill="both", expand=True, pady=(0, 20))
        
        # ───────────── Action Buttons ─────────────
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x")
        
        cancel_btn = ctk.CTkButton(btn_frame, text="✕ Cancel", width=120, height=44,
                                   fg_color=self.input_bg, 
                                   hover_color="#475569",
                                   border_width=2, 
                                   border_color=self.border_color,
                                   text_color=self.text_primary,
                                   font=("Segoe UI", 12, "bold"),
                                   command=self._on_cancel)
        cancel_btn.pack(side="left", padx=(0, 10))
        
        btn_color = self.accent_green if action_type == "Review" else self.accent_red
        btn_hover = "#059669" if action_type == "Review" else "#dc2626"
        btn_text = " Approve" if action_type == "Review" else "✕ Reject"
        
        submit_btn = ctk.CTkButton(btn_frame, text=btn_text, height=44,
                                   fg_color=btn_color, 
                                   hover_color=btn_hover,
                                   text_color="#ffffff", 
                                   font=("Segoe UI", 12, "bold"),
                                   corner_radius=8,
                                   command=self._on_submit)
        submit_btn.pack(fill="x", side="right")
        
        # Center dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() - self.winfo_width()) // 2
        y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
        
        self.after(100, self._set_initial_focus)

    def _set_initial_focus(self):
        """Focus vào textbox khi dialog mở"""
        self.note_textbox.focus_set()
        self.note_textbox.mark_set("insert", "1.0") 

    def _on_submit(self):
        """Validate và lưu kết quả"""
        status = self.status_var.get()
        note = self.note_textbox.get("1.0", "end-1c").strip()
        
        # Validate note length for REJECTED
        if status == "REJECTED" and len(note) < 10:
            messagebox.showwarning("Validation Error", 
                                 "Rejection note must be at least 10 characters.",
                                 parent=self)
            self.note_textbox.focus_set()
            return
        
        self.result = (status, note)
        self.destroy()
    
    def _on_cancel(self):
        """Cancel dialog"""
        self.result = None
        self.destroy()
    
    def show(self):
        """Show dialog and wait for result"""
        self.wait_window()
        return self.result

# =========================================================================
# 2. REVIEW OT DIALOG (MAIN UI) - ENHANCED
# =========================================================================

class ReviewOtDialog:
    """Admin Review OT Dialog - Tabbed Interface (Pending & History)"""
    
    def __init__(self, parent, api_client, colors):
        self.api_client = api_client 
        self.colors = colors
        self.all_requests: List[Dict[str, Any]] = [] 
        # Khởi tạo search_date_var
        self.search_date_var = ctk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        self.current_search_date = None
        
        # Window Setup
        self.dialog = ctk.CTkToplevel(parent)
        self.dialog.title("Overtime Management System")
        self.dialog.geometry("1200x750") 
        
        # Colors - Enhanced
        self.bg_dark = self.colors.get('bg_dark', "#0f172a") 
        self.bg_card = self.colors.get('bg_card', "#1e293b")
        self.bg_light = "#2d3748" 
        self.accent_blue = self.colors.get('accent_blue', "#3b82f6")
        self.accent_green = self.colors.get('accent_green', "#22c55e")
        self.accent_red = self.colors.get('accent_red', "#ef4444")
        self.accent_purple = "#8b5cf6"
        
        self.dialog.configure(fg_color=self.bg_dark)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.dialog.update_idletasks()
        try:
            x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
            y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
            self.dialog.geometry(f"+{x}+{y}")
        except: pass
        
        self.setup_ui() 
        # Ban đầu chỉ load tất cả PENDING (date=None)
        self.load_data(is_initial_load=True) 

    def load_data(self, search_date: Optional[str] = None, is_initial_load: bool = False):
        """Load OT data. Nếu có search_date, chỉ tải dữ liệu History cho ngày đó."""
        
        # 1. Clear và Loading
        for widget in self.pending_container.winfo_children(): widget.destroy()
        for widget in self.history_container.winfo_children(): widget.destroy()

        # Hiển thị Loading State (Áp dụng cho cả hai tab)
        loading_frame_pending = ctk.CTkFrame(self.pending_container, fg_color="transparent")
        loading_frame_pending.pack(expand=True, fill="both")
        ctk.CTkLabel(loading_frame_pending, text=" Loading...", 
                     font=("Segoe UI", 13), text_color="#94a3b8").pack(pady=50)

        loading_frame_history = ctk.CTkFrame(self.history_container, fg_color="transparent")
        loading_frame_history.pack(expand=True, fill="both")
        ctk.CTkLabel(loading_frame_history, text=" Loading...", 
                     font=("Segoe UI", 13), text_color="#94a3b8").pack(pady=50)

        # 2. Xử lý Search Date
        if search_date and self._validate_date_format(search_date):
            self.current_search_date = search_date
        elif is_initial_load:
            # Khi load ban đầu, ta chỉ cần date=None (Backend sẽ trả về TẤT CẢ PENDING và 90 ngày History)
            self.current_search_date = None
        else:
            self.current_search_date = None # Refresh All cũng coi là date=None

        # 3. Chạy Thread
        threading.Thread(target=self._fetch_and_render_data, daemon=True).start()

    def setup_ui(self):
        # === HEADER ===
        header = ctk.CTkFrame(self.dialog, fg_color="transparent", height=80)
        header.pack(fill="x", padx=30, pady=(20, 10))
        
        ctk.CTkLabel(header, text=" OVERTIME REQUESTS", 
                     font=("Segoe UI", 26, "bold"), text_color="white").pack(side="left")
        
        # Refresh Button
        ctk.CTkButton(header, text="↻ Refresh All", width=130, height=38,
                      fg_color=self.accent_blue, hover_color="#2563eb",
                      font=("Segoe UI", 12, "bold"),
                      corner_radius=8,
                      command=lambda: self.load_data()).pack(side="right")

        # === TAB VIEW ===
        self.tab_view = ctk.CTkTabview(self.dialog, 
                                       fg_color=self.bg_dark, 
                                       segmented_button_fg_color=self.bg_card,
                                       segmented_button_selected_color=self.accent_blue,
                                       segmented_button_selected_hover_color="#2563eb")
        self.tab_view.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.pending_tab = self.tab_view.add(" Pending Review")
        self.history_tab = self.tab_view.add("📚 Review History")
        
        self._setup_tab_content(self.pending_tab)
        self._setup_tab_content(self.history_tab)
        
    def _setup_tab_content(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)
        
        if tab == self.history_tab:
            # === HISTORY SEARCH BAR - ENHANCED & FIXED TEXT COLOR ===
            search_frame = ctk.CTkFrame(tab, fg_color=self.bg_card, corner_radius=10)
            search_frame.grid(row=0, column=0, sticky="new", padx=15, pady=15)
            search_frame.grid_columnconfigure(1, weight=1)

            # Label with icon
            ctk.CTkLabel(search_frame, text=" Search Date:", 
                         font=("Segoe UI", 13, "bold"),
                         text_color="white").grid(row=0, column=0, padx=20, pady=15, sticky="w")
            
            # Date Entry - FIXED TEXT COLOR TO WHITE
            self.date_entry = ctk.CTkEntry(search_frame, 
                                           textvariable=self.search_date_var,
                                           width=180, 
                                           height=38,
                                           fg_color=self.bg_light,
                                           text_color="white",  # <=== FIXED HERE
                                           font=("Segoe UI", 12),
                                           border_color="#475569",
                                           border_width=2,
                                           corner_radius=8)
            self.date_entry.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="w")
            
            # Placeholder hint
            ctk.CTkLabel(search_frame, text="(YYYY-MM-DD)", 
                         font=("Segoe UI", 10),
                         text_color="#64748b").grid(row=0, column=2, padx=(0, 20), sticky="w")

            # Search Button
            ctk.CTkButton(search_frame, text=" Search", width=120, height=38,
                          fg_color=self.accent_blue, hover_color="#2563eb",
                          font=("Segoe UI", 12, "bold"),
                          corner_radius=8,
                          command=self._handle_search).grid(row=0, column=3, padx=(0, 20), pady=15)
            
            # Scroll container for History
            scroll_container = ctk.CTkScrollableFrame(tab, fg_color="transparent")
            scroll_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
            tab.grid_rowconfigure(1, weight=1)
            self.history_container = scroll_container

        else: # Pending Tab (Chỉ cần scroll container)
            scroll_container = ctk.CTkScrollableFrame(tab, fg_color="transparent")
            scroll_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
            self.pending_container = scroll_container

    def _handle_search(self):
        """Xử lý sự kiện khi nút Search được nhấn."""
        search_date_str = self.search_date_var.get().strip()
        
        if not self._validate_date_format(search_date_str):
            messagebox.showwarning("Invalid Date", "Vui lòng nhập ngày theo định dạng YYYY-MM-DD.")
            return

        self.load_data(search_date=search_date_str)
        
    def _validate_date_format(self, date_str: str) -> bool:
        """Kiểm tra định dạng ngày YYYY-MM-DD."""
        try:
            datetime.datetime.strptime(date_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def _fetch_and_render_data(self):
        """Lấy dữ liệu API trong thread và render trên luồng chính."""
        try:
            # API Call: Backend trả về tất cả status cho ngày/phạm vi đã chọn.
            # Logic: Nếu có current_search_date (tức là đang Search History), ta dùng nó. 
            # Nếu không (Load/Refresh Pending), ta dùng date=None để Backend trả về TẤT CẢ PENDING và History 90 ngày.
            
            # Nếu self.current_search_date là None, Backend sẽ tự động trả về phạm vi mặc định (All Pending + History 90 days)
            start_date_param = self.current_search_date if self.current_search_date and self._validate_date_format(self.current_search_date) else None
            
            self.all_requests = self.api_client.get_pending_ot(date=start_date_param) 
            
            self.dialog.after(0, self._process_and_render_tabs)
        except Exception as e:
            self.dialog.after(0, lambda: messagebox.showerror("Lỗi API", f"Không thể tải OT:\n{e}"))
            self.all_requests = []
            self.dialog.after(0, self._process_and_render_tabs)

    def _process_and_render_tabs(self):
        """Phân loại dữ liệu và render cho từng tab."""
        
        is_searching_single_day = (self.current_search_date and 
                                   self._validate_date_format(self.current_search_date) and 
                                   self.current_search_date != date.today().strftime("%Y-%m-%d"))

        if is_searching_single_day:
            # Chế độ 1: Đang tìm kiếm 1 ngày cụ thể (Chỉ hiển thị History)
            pending_list = []
            # Lọc chỉ lấy đơn của ngày tìm kiếm VÀ không phải PENDING
            history_list = [
                req for req in self.all_requests 
                if req.get('requestDate') == self.current_search_date and 
                   req.get('status') != 'PENDING'
            ]
        else:
            # Chế độ 2: Load ban đầu / Refresh All (Hiển thị tất cả Pending và History 90 ngày)
            pending_list = [req for req in self.all_requests if req.get('status') == 'PENDING']
            history_list = [req for req in self.all_requests if req.get('status') != 'PENDING']

        self._render_cards_in_container(self.pending_container, pending_list, is_pending_tab=True)
        self._render_cards_in_container(self.history_container, history_list, is_pending_tab=False)

    def _render_cards_in_container(self, container, requests_list, is_pending_tab: bool):
        """Render các card vào container cụ thể."""
        for widget in container.winfo_children():
            widget.destroy()

        if not requests_list:
            empty_frame = ctk.CTkFrame(container, fg_color="transparent")
            empty_frame.pack(expand=True, pady=80)
            
            icon = "" if is_pending_tab else "📚"
            ctk.CTkLabel(empty_frame, text=icon, font=("Segoe UI", 60)).pack()
            
            text = "No pending requests" if is_pending_tab else "No review history found"
            ctk.CTkLabel(empty_frame, text=text, 
                         font=("Segoe UI", 16, "bold"), text_color="#cbd5e1").pack(pady=(15, 5))
            
            subtext = "All caught up!" if is_pending_tab else "Try searching for a different date"
            ctk.CTkLabel(empty_frame, text=subtext, 
                         font=("Segoe UI", 12), text_color="#64748b").pack()
            return
            
        for request in requests_list:
            self._create_ot_card(container, request, is_pending_tab)

    def _create_ot_card(self, container, request, is_pending_tab: bool):
        """Tạo một card yêu cầu OT với Enhanced Styling."""
        
        status = request.get('status', 'N/A')
        
        # Shadow effect (Giữ nguyên)
        card_shadow = ctk.CTkFrame(container, fg_color="#000000", corner_radius=14)
        card_shadow.pack(fill="x", pady=10, padx=15)
        
        card = ctk.CTkFrame(card_shadow, fg_color=self.bg_card, corner_radius=12)
        card.pack(fill="x", padx=2, pady=2)
        card.grid_columnconfigure(1, weight=1) 
        
        # Status color bar
        status_colors = {
            "PENDING": self.accent_purple,
            "APPROVED": self.accent_green,
            "REJECTED": self.accent_red,
            "CANCELED": "#64748b"
        }
        status_bar_color = status_colors.get(status, "#64748b")
        
        status_bar = ctk.CTkFrame(card, width=5, fg_color=status_bar_color, corner_radius=0)
        status_bar.grid(row=0, column=0, sticky="ns", rowspan=2)
        
        # === LEFT: User Info with enhanced avatar ===
        user_frame = ctk.CTkFrame(card, fg_color="transparent")
        user_frame.grid(row=0, column=1, sticky="w", padx=25, pady=20)
        
        name = request.get('fullName', 'Unknown')
        initial = name[0].upper() if name else "?"
        
        # Fixed: Use color pairs for avatar background effect (Mã màu 6 chữ số)
        avatar_color_pairs = [
            ('#3b82f6', '#1e3a5f'),  # blue & dark blue
            ('#8b5cf6', '#392d5c'),  # purple & dark purple
            ('#ec4899', '#4e283d'),  # pink & dark pink
            ('#f59e0b', '#4e330a'),  # amber & dark amber
            ('#10b981', '#103e33')   # green & dark green
        ]
        color_pair = avatar_color_pairs[hash(name) % len(avatar_color_pairs)]
        avatar_color = color_pair[0]
        avatar_outer_color = color_pair[1]
        
        avatar_outer = ctk.CTkFrame(user_frame, width=58, height=58, corner_radius=29, fg_color=avatar_outer_color)
        avatar_outer.pack(side="left", padx=(0, 4))
        avatar_outer.pack_propagate(False)
        
        avatar = ctk.CTkFrame(avatar_outer, width=52, height=52, corner_radius=26, fg_color=avatar_color)
        avatar.place(relx=0.5, rely=0.5, anchor="center")
        avatar.pack_propagate(False)
        ctk.CTkLabel(avatar, text=initial, font=("Segoe UI", 20, "bold"), text_color="white").place(relx=0.5, rely=0.5, anchor="center")
        
        text_f = ctk.CTkFrame(user_frame, fg_color="transparent")
        text_f.pack(side="left", padx=15)
        
        ctk.CTkLabel(text_f, text=name, font=("Segoe UI", 15, "bold"), text_color="white").pack(anchor="w")
        
        employee_badge = ctk.CTkFrame(text_f, fg_color=self.bg_light, corner_radius=5)
        employee_badge.pack(anchor="w", pady=(4, 0))
        ctk.CTkLabel(employee_badge, text=f" {request.get('employeeCode', 'N/A')}", 
                     font=("Segoe UI", 10), text_color="#94a3b8", padx=8, pady=2).pack()

        # === MIDDLE: Request Info with icons ===
        time_frame = ctk.CTkFrame(card, fg_color="transparent")
        time_frame.grid(row=0, column=2, sticky="w", padx=15)
        
        # Date and hours with icons
        info_row = ctk.CTkFrame(time_frame, fg_color="transparent")
        info_row.pack(anchor="w", pady=(0, 8))
        
        date_label = ctk.CTkLabel(info_row, text=f" {request.get('requestDate', 'N/A')}", 
                                 font=("Segoe UI", 12, "bold"), text_color="white")
        date_label.pack(side="left", padx=(0, 15))
        
        hours_frame = ctk.CTkFrame(info_row, fg_color="#1e40af", corner_radius=6)
        hours_frame.pack(side="left")
        ctk.CTkLabel(hours_frame, text=f" {request.get('hoursRequested', 0.0)}h", 
                     font=("Segoe UI", 12, "bold"), text_color="white", padx=10, pady=4).pack()
        
        # Status badge
        badge_styles = {
            "PENDING": {"bg": self.accent_purple, "text": "#d8b4fe", "border": "#7c3aed"},
            "APPROVED": {"bg": self.accent_green, "text": "#bbf7d0", "border": "#22c55e"},
            "REJECTED": {"bg": self.accent_red, "text": "#fecaca", "border": "#ef4444"},
            "CANCELED": {"bg": "#475569", "text": "#cbd5e1", "border": "#64748b"}
        }
        style = badge_styles.get(status, badge_styles["CANCELED"])
        
        badge = ctk.CTkFrame(time_frame, fg_color=style["bg"], corner_radius=8)
        badge.pack(anchor="w", pady=(0, 8))
        
        status_icon = {"PENDING": "", "APPROVED": "", "REJECTED": "✕", "CANCELED": "⊘"}.get(status, "•")
        ctk.CTkLabel(badge, text=f"{status_icon} {status}", font=("Segoe UI", 11, "bold"), 
                     text_color=style["text"], padx=12, pady=4).pack()
        
        # Reason/Note
        review_note = request.get('reviewNote')
        reason = request.get('reason')
        note_display = review_note or reason or 'No details provided'
        
        if not isinstance(note_display, str):
            note_display = str(note_display)

        max_length = 60
        display_text = note_display if len(note_display) <= max_length else note_display[:max_length] + "..."
        
        details_frame = ctk.CTkFrame(time_frame, fg_color=self.bg_light, corner_radius=6)
        details_frame.pack(anchor="w", fill="x")
        ctk.CTkLabel(details_frame, text=f"💬 {display_text}", 
                     font=("Segoe UI", 10), text_color="#94a3b8", 
                     padx=10, pady=6, anchor="w").pack(fill="x")

        # === RIGHT: Actions with enhanced buttons ===
        action_frame = ctk.CTkFrame(card, fg_color="transparent")
        action_frame.grid(row=0, column=3, sticky="e", padx=25, pady=20)
        
        if is_pending_tab:
            btn_container = ctk.CTkFrame(action_frame, fg_color="transparent")
            btn_container.pack()
            
            # Reject Button with icon
            ctk.CTkButton(btn_container, text="✕ Reject", width=95, height=38,
                          corner_radius=8,
                          fg_color="transparent", border_width=2, border_color=self.accent_red, 
                          text_color=self.accent_red,
                          hover_color="#450a0a",
                          font=("Segoe UI", 11, "bold"),
                          command=lambda r=request: self.reject_ot(r, card_shadow)).pack(side="left", padx=(0, 10))
            
            # Approve Button with icon
            ctk.CTkButton(btn_container, text=" Approve", width=105, height=38,
                          corner_radius=8,
                          fg_color=self.accent_green, hover_color="#15803d", text_color="white",
                          font=("Segoe UI", 11, "bold"),
                          command=lambda r=request: self.approve_ot(r, card_shadow)).pack(side="left")
        else:
            # Re-review section with approver info
            history_info = ctk.CTkFrame(action_frame, fg_color="transparent")
            history_info.pack()
            
            approver = request.get('approverName', 'System')
            ctk.CTkLabel(history_info, text=f" Reviewed by:", 
                         font=("Segoe UI", 9), text_color="#64748b").pack(anchor="e")
            ctk.CTkLabel(history_info, text=approver, 
                         font=("Segoe UI", 11, "bold"), text_color="#94a3b8").pack(anchor="e", pady=(2, 10))
            
            # Re-review Button
            ctk.CTkButton(history_info, text="🔄 Re-review", width=110, height=38,
                          corner_radius=8,
                          fg_color=self.accent_blue, hover_color="#2563eb",
                          font=("Segoe UI", 11, "bold"),
                          command=lambda r=request: self._open_re_review_dialog(r, card_shadow)).pack()

    def approve_ot(self, request, card_widget):
        request_id = request.get('id') 
        name = request.get('fullName')
        
        if request_id is None or not isinstance(request_id, (int, float)):
            messagebox.showerror("Error", "Request ID is missing or invalid. Cannot approve.")
            return

        if messagebox.askyesno("Confirm", f"Quick Approve OT for {name} ({request_id})?"):
            threading.Thread(
                target=self._send_review_request,
                args=(int(request_id), "APPROVED", "Quick Approve by Admin", card_widget),
                daemon=True
            ).start()

    def reject_ot(self, request, card_widget):
        """Sử dụng Custom Dialog cho việc từ chối (REJECT) và nhập Note."""
        request_id = request.get('id')
        
        if request_id is None or not isinstance(request_id, (int, float)):
            messagebox.showerror("Error", "Request ID is missing or invalid. Cannot reject.")
            return
            
        dialog = OtReviewCustomDialog(self.dialog, "N/A", self.colors, action_type="Reject")
        
        result = dialog.show() 
        
        if result:
            status, reason = result
            if status == "REJECTED":
                self._handle_review_with_note(request_id, status, reason, card_widget)

    def _open_re_review_dialog(self, request, card_widget):
        """Mở Custom Dialog cho phép Admin chọn trạng thái mới (APPROVED/REJECTED)"""
        request_id = request.get('id')
        current_status = request.get('status', 'PENDING')
        
        if request_id is None:
            messagebox.showerror("Error", "Request ID is missing.")
            return

        dialog = OtReviewCustomDialog(self.dialog, current_status, self.colors, action_type="Re-review")
        
        result = dialog.show() 
        
        if result:
            status, reason = result
            self._handle_review_with_note(request_id, status, reason, card_widget)
            
    def _handle_review_with_note(self, request_id, status, reason, card_widget):
        """Hàm xử lý sau khi nhận được Status và Note từ Custom Dialog."""
        threading.Thread(
            target=self._send_review_request,
            args=(int(request_id), status, reason, card_widget),
            daemon=True
        ).start()

    def _send_review_request(self, request_id, status, reason, card_widget):
        """Thực hiện gọi API review OT trong thread."""
        self.dialog.after(0, lambda: card_widget.configure(fg_color="#334155"))

        try:
            success = self.api_client.review_ot(request_id, status, reason) 
            
            self.dialog.after(0, lambda: self._handle_review_result(success, status, card_widget))
            
        except Exception as e:
            self.dialog.after(0, lambda: messagebox.showerror("Lỗi API", f"Lỗi xử lý duyệt OT: {e}"))
            self.dialog.after(0, self.load_data) 

    def _handle_review_result(self, success, status, card_widget):
        if success:
            messagebox.showinfo("Success", f"Đã {status.lower()} yêu cầu OT.")
            self.load_data() 
        else:
            messagebox.showerror("Error", "Thao tác duyệt/từ chối thất bại.")
            
    def _format_time(self, time_str):
        if not time_str: return "--:--"
        if isinstance(time_str, str) and 'T' in time_str: return time_str.split('T')[1][:5]
        if isinstance(time_str, list) and len(time_str) >= 2:
            return f"{time_str[0]:02d}:{time_str[1]:02d}"
        return time_str[:5]

def show_review_ot_dialog(parent, api_client, colors):
    ReviewOtDialog(parent, api_client, colors)