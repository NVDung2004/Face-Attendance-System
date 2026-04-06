"""User info panel - Clean & Modern UI"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime
from collections import deque
import customtkinter as ctk


class UserInfoPanelComponent:
    """User info panel with clean scrollable list"""
    
    def __init__(self, parent, colors):
        self.colors = colors
        self.user_history = deque(maxlen=20)
        self.setup_panel(parent)
    
    def setup_panel(self, parent):
        """Setup clean panel UI"""
        
        # Main container
        self.container = ctk.CTkFrame(
            parent,
            fg_color=self.colors.get('bg_card', '#1c1c1c'),
            corner_radius=12,
            border_width=1,
            border_color=self.colors.get('border', '#2a2a2a')
        )
        # Slightly reduce padding so the panel fits better in constrained widths
        self.container.pack(fill="both", expand=True, padx=12, pady=12)
        
        # Header
        header = ctk.CTkFrame(self.container, fg_color="transparent", height=50)
        header.pack(fill="x", padx=16, pady=(16, 8))
        header.pack_propagate(False)
        
        title_frame = ctk.CTkFrame(header, fg_color="transparent")
        title_frame.pack(side="left", fill="y")
        
        ctk.CTkLabel(
            title_frame,
            text="Check-in History",
            font=("Segoe UI", 14, "bold"),
            text_color=self.colors.get('text_primary', '#fafafa')
        ).pack(side="left")
        
        # Counter badge
        self.counter_badge = ctk.CTkLabel(
            title_frame,
            text="0",
            font=("Segoe UI", 10, "bold"),
            text_color="white",
            fg_color=self.colors.get('bg_card_light', '#262626'),
            corner_radius=10,
            width=28,
            height=22
        )
        self.counter_badge.pack(side="left", padx=(10, 0))
        
        # Clear button
        clear_btn = ctk.CTkButton(
            header,
            text="Clear",
            width=60,
            height=28,
            font=("Segoe UI", 11),
            fg_color="transparent",
            hover_color=self.colors.get('bg_card_light', '#262626'),
            text_color=self.colors.get('text_muted', '#737373'),
            border_width=1,
            border_color=self.colors.get('border', '#2a2a2a'),
            corner_radius=6,
            command=self.clear_all_history
        )
        clear_btn.pack(side="right")
        
        # Divider
        divider = ctk.CTkFrame(
            self.container,
            fg_color=self.colors.get('border', '#2a2a2a'),
            height=1
        )
        divider.pack(fill="x", padx=16, pady=(0, 8))
        
        # Scrollable content area
        self.scroll_frame = ctk.CTkScrollableFrame(
            self.container,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color=self.colors.get('bg_card_light', '#262626'),
            scrollbar_button_hover_color=self.colors.get('bg_card_hover', '#363636')
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        
        # Empty state
        self.empty_label = ctk.CTkLabel(
            self.scroll_frame,
            text="No check-ins yet\nWaiting for attendance...",
            font=("Segoe UI", 12),
            text_color=self.colors.get('text_muted', '#737373'),
            justify="center"
        )
        self.empty_label.pack(expand=True, pady=40)
        
        # Footer
        footer = ctk.CTkFrame(self.container, fg_color="transparent", height=32)
        footer.pack(fill="x", padx=16, pady=(0, 12))
        footer.pack_propagate(False)
        
        self.footer_label = ctk.CTkLabel(
            footer,
            text="Ready for check-in",
            font=("Segoe UI", 10),
            text_color=self.colors.get('text_muted', '#737373')
        )
        self.footer_label.pack(side="left")
    
    def update_user_info(self, result):
        """Add new user to history"""
        if not result:
            return
        
        # Hide empty state
        self.empty_label.pack_forget()
        
        # Add to history
        self.user_history.append(result)
        
        # Update counter
        count = len(self.user_history)
        self.counter_badge.configure(text=str(count))
        
        # Create user card
        self._create_user_card(result, count)
        
        # Update footer
        name = result.get('fullName', 'Unknown')
        time_now = datetime.now().strftime('%H:%M:%S')
        self.footer_label.configure(text=f"Last: {name} at {time_now}")
    
    def _create_user_card(self, result, index):
        """Create a clean user info card"""
        
        # Card container
        card = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=self.colors.get('bg_card_light', '#262626'),
            corner_radius=10,
            border_width=1,
            border_color=self.colors.get('border', '#2a2a2a')
        )
        card.pack(fill="x", pady=(0, 8), padx=4)
        
        # Card content
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=14, pady=12)
        
        # Top row: Avatar + Name + Status
        top_row = ctk.CTkFrame(content, fg_color="transparent")
        top_row.pack(fill="x")
        
        # Avatar circle
        name = result.get('fullName', 'Unknown')
        initial = name[0].upper() if name else "?"
        
        avatar = ctk.CTkLabel(
            top_row,
            text=initial,
            font=("Segoe UI", 13, "bold"),
            text_color="white",
            fg_color=self.colors.get('bg_card_hover', '#363636'),
            corner_radius=18,
            width=36,
            height=36
        )
        avatar.pack(side="left")
        
        # Name and code column
        info_col = ctk.CTkFrame(top_row, fg_color="transparent")
        info_col.pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        ctk.CTkLabel(
            info_col,
            text=name,
            font=("Segoe UI", 12, "bold"),
            text_color=self.colors.get('text_primary', '#fafafa'),
            anchor="w"
        ).pack(fill="x")
        
        code = result.get('employeeCode', 'N/A')
        ctk.CTkLabel(
            info_col,
            text=code,
            font=("Segoe UI", 10),
            text_color=self.colors.get('text_muted', '#737373'),
            anchor="w"
        ).pack(fill="x")
        
        # Status badge
        status = result.get('attendanceStatus', 'N/A')
        status_info = self._get_status_style(status)
        
        status_badge = ctk.CTkLabel(
            top_row,
            text=status_info['text'],
            font=("Segoe UI", 9, "bold"),
            text_color=status_info['text_color'],
            fg_color=status_info['bg_color'],
            corner_radius=4,
            height=24,
            padx=8
        )
        status_badge.pack(side="right")
        
        # Divider
        divider = ctk.CTkFrame(
            content,
            fg_color=self.colors.get('border', '#2a2a2a'),
            height=1
        )
        divider.pack(fill="x", pady=(10, 8))
        
        # Bottom row: Times
        bottom_row = ctk.CTkFrame(content, fg_color="transparent")
        bottom_row.pack(fill="x")
        
        # Check-in time
        check_in = self._format_time(result.get('checkInTime', ''))
        self._add_time_item(bottom_row, "IN", check_in, "left")
        
        # Check-out time
        check_out = self._format_time(result.get('checkOutTime', ''))
        self._add_time_item(bottom_row, "OUT", check_out, "right")
        
        # Department (middle)
        dept = result.get('department', '')
        if dept:
            dept_label = ctk.CTkLabel(
                bottom_row,
                text=dept,
                font=("Segoe UI", 9),
                text_color=self.colors.get('text_muted', '#737373')
            )
            dept_label.pack(expand=True)
    
    def _add_time_item(self, parent, label, value, side):
        """Add time display item"""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(side=side)
        
        ctk.CTkLabel(
            frame,
            text=label,
            font=("Segoe UI", 9),
            text_color=self.colors.get('text_muted', '#737373')
        ).pack(side="left")
        
        ctk.CTkLabel(
            frame,
            text=value,
            font=("Segoe UI", 10, "bold"),
            text_color=self.colors.get('text_secondary', '#a3a3a3')
        ).pack(side="left", padx=(4, 0))
    
    def _get_status_style(self, status):
        """Get status styling"""
        styles = {
            'ON_TIME': {
                'text': 'On Time',
                'bg_color': self.colors.get('success_bg', '#052e16'),
                'text_color': self.colors.get('accent_green', '#22c55e')
            },
            'LATE': {
                'text': 'Late',
                'bg_color': self.colors.get('warning_bg', '#422006'),
                'text_color': self.colors.get('accent_orange', '#f59e0b')
            },
            'EARLY_LEAVE': {
                'text': 'Early Leave',
                'bg_color': self.colors.get('warning_bg', '#422006'),
                'text_color': self.colors.get('accent_orange', '#f59e0b')
            },
            'LATE_EARLY_LEAVE': {
                'text': 'Late & Early',
                'bg_color': self.colors.get('error_bg', '#450a0a'),
                'text_color': self.colors.get('accent_red', '#ef4444')
            },
            'FULL_TIME': {
                'text': 'Full Time',
                'bg_color': self.colors.get('success_bg', '#052e16'),
                'text_color': self.colors.get('accent_green', '#22c55e')
            },
            'ABSENT': {
                'text': 'Absent',
                'bg_color': self.colors.get('error_bg', '#450a0a'),
                'text_color': self.colors.get('accent_red', '#ef4444')
            },
        }
        return styles.get(status, {
            'text': status or 'N/A',
            'bg_color': self.colors.get('bg_card', '#1c1c1c'),
            'text_color': self.colors.get('text_muted', '#737373')
        })
    
    def _format_time(self, time_str):
        """Format time string"""
        if not time_str:
            return '--:--'
        try:
            if 'T' in time_str:
                return time_str.split('T')[1][:5]
            return time_str[:5]
        except:
            return '--:--'
    
    def clear_all_history(self):
        """Clear all history"""
        self.user_history.clear()
        
        # Clear cards
        for widget in self.scroll_frame.winfo_children():
            if widget != self.empty_label:
                widget.destroy()
        
        # Show empty state
        self.empty_label.pack(expand=True, pady=40)
        
        # Reset counter
        self.counter_badge.configure(text="0")
        
        # Reset footer
        self.footer_label.configure(text="Ready for check-in")
    
    def clear_user_info(self):
        """Alias for clear_all_history"""
        self.clear_all_history()
    
    def reset_user_info(self):
        """Alias for clear_all_history"""
        self.clear_all_history()
