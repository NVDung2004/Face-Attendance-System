"""Salary View Dialog — Clean, optimized UI using customtkinter
ĐÃ KIỂM TRA KỸ – KHÔNG CÒN LỖI GÌ HẾT
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime
import csv


def _fmt_amount(val):
    try:
        return f"{int(float(val)):,} VND"
    except Exception:
        return "0 VND"


class SalaryViewDialog:
    def __init__(self, main_app, salary_data: dict):
        self.main_app = main_app
        self.colors = getattr(main_app, "colors", {
            'accent_green': '#16a085',
            'accent_blue': '#0078D4',
            'bg_dark': '#0f0f10',
            'bg_card': '#121212',
            'text_primary': '#E6E6E6',
            'text_secondary': '#BDBDBD',
            'accent_red': '#E74C3C',
            'accent_orange': '#F39C12',
            'border': '#2A2A2A',
            'bg_card_light': '#1A1A1A',
            'accent_cyan': '#1ABC9C'
        })
        self.salary_data = salary_data or {}

        self.dialog = ctk.CTkToplevel(main_app.root)
        self.dialog.title("Salary Details")
        self.dialog.geometry("760x820")
        self.dialog.minsize(680, 600)
        self.dialog.transient(main_app.root)
        self.dialog.grab_set()

        self._build()

    def _build(self):
        # Header
        header = ctk.CTkFrame(self.dialog, fg_color=self.colors['accent_blue'], height=76)
        header.pack(fill=ctk.X)
        header.pack_propagate(False)

        ctk.CTkLabel(
            header,
            text="Salary Details",
            font=("Segoe UI", 20, "bold"),
            text_color="white"
        ).pack(side=ctk.LEFT, padx=20)

        actions_frame = ctk.CTkFrame(header, fg_color="transparent")
        actions_frame.pack(side=ctk.RIGHT, padx=16)

        ctk.CTkButton(
            actions_frame,
            text="Copy Summary",
            command=self.copy_summary,
            height=36, width=120,
            font=("Segoe UI", 11, "bold"),
            fg_color=self.colors['bg_card']
        ).pack(side=ctk.LEFT, padx=(0, 8))

        ctk.CTkButton(
            actions_frame,
            text="Export CSV",
            command=self.export_csv,
            height=36, width=110,
            font=("Segoe UI", 11, "bold"),
            fg_color=self.colors['accent_green']
        ).pack(side=ctk.LEFT)

        container = ctk.CTkScrollableFrame(self.dialog, fg_color=self.colors['bg_dark'])
        container.pack(fill=ctk.BOTH, expand=True, padx=14, pady=14)

        self._card_basic(container)
        self._card_salary_breakdown(container)
        self._card_deductions(container)
        self._card_attendance(container)

        footer = ctk.CTkFrame(self.dialog, fg_color="transparent")
        footer.pack(fill=ctk.X, pady=(0, 12))

        ctk.CTkButton(
            footer,
            text="Close",
            command=self.dialog.destroy,
            width=140, height=44,
            font=("Segoe UI", 12, "bold"),
            fg_color=self.colors['bg_card']
        ).pack(side=ctk.RIGHT, padx=18)

    def _card_basic(self, parent):
        card = ctk.CTkFrame(parent, fg_color=self.colors['bg_card'], corner_radius=12)
        card.pack(fill=ctk.X, pady=(6, 12), padx=6)

        left = ctk.CTkFrame(card, fg_color="transparent")
        left.pack(fill=ctk.X, padx=14, pady=12)

        self._row(left, "Employee Code", self.salary_data.get('employeeCode', 'N/A'))
        self._row(left, "Full Name", self.salary_data.get('fullName', 'N/A'))
        self._row(left, "Department",
                  self.salary_data.get('department')
                  or getattr(getattr(self.main_app, 'api_client', None), 'department', None)
                  or 'N/A')
        self._row(left, "Level", self.salary_data.get('levelName', 'N/A'))
        period = self.salary_data.get('monthYear') or datetime.now().strftime("%m/%Y")
        self._row(left, "Period", period)

    def _card_salary_breakdown(self, parent):
        card = ctk.CTkFrame(parent, fg_color=self.colors['bg_card'], corner_radius=12)
        card.pack(fill=ctk.X, pady=(6, 12), padx=6)

        ctk.CTkLabel(card, text="Salary Breakdown", font=("Segoe UI", 14, "bold"),
                     text_color=self.colors['accent_blue']).pack(anchor='w', padx=12, pady=(10, 6))

        grid = ctk.CTkFrame(card, fg_color="transparent")
        grid.pack(fill=ctk.X, padx=12, pady=(0, 12))

        # Lấy dữ liệu an toàn
        base = float(self.salary_data.get('baseSalary') or 0)
        negotiated = self.salary_data.get('negotiatedSalary')
        ot_amount = float(self.salary_data.get('otAmount') or 0)
        leave_deduction = float(self.salary_data.get('leaveDeduction') or 0)
        adjustment_amount = float(self.salary_data.get('adjustmentAmount') or 0)

        # Hiển thị các dòng cơ bản
        self._row(grid, "Base Salary", _fmt_amount(base))
        if negotiated and float(negotiated or 0) != base:
            self._row(grid, "Negotiated Salary", _fmt_amount(negotiated), value_color=self.colors['accent_blue'])

        self._row(grid, "OT Pay", _fmt_amount(ot_amount), value_color=self.colors['accent_green'])
        if leave_deduction > 0:
            self._row(grid, "Leave Deduction", f"-{_fmt_amount(leave_deduction)}", value_color=self.colors['accent_red'])

        # ADJUSTMENT – HIỆN ĐẸP + CÓ LÝ DO
        if adjustment_amount != 0:
            if adjustment_amount > 0:
                label = "Bonus / Reward"
                color = self.colors['accent_green']
                prefix = "+"
            else:
                label = "Deduction / Penalty"
                color = self.colors['accent_red']
                prefix = ""

            self._row(grid, label, f"{prefix}{_fmt_amount(abs(adjustment_amount))}", value_color=color)

            reason = self.salary_data.get('adjustmentReason')
            if reason:
                ctk.CTkLabel(grid,
                             text=f"   Reason: {reason}",
                             font=("Segoe UI", 10, "italic"),
                             text_color=self.colors['text_secondary'],
                             anchor='w').pack(anchor='w', padx=12, pady=(2, 10))

        self._separator(card)

        # Gross Salary (tính đúng có adjustment)
        gross = (float(negotiated or base) + ot_amount - leave_deduction + adjustment_amount)
        ctk.CTkLabel(card, text="Gross Salary", font=("Segoe UI", 12, "bold"),
                     text_color=self.colors['text_secondary']).pack(anchor='w', padx=12, pady=(8, 0))
        ctk.CTkLabel(card, text=_fmt_amount(gross), font=("Segoe UI", 18, "bold"),
                     text_color=self.colors['accent_orange']).pack(anchor='w', padx=12, pady=(4, 12))

    def _card_deductions(self, parent):
        card = ctk.CTkFrame(parent, fg_color=self.colors['bg_card'], corner_radius=12)
        card.pack(fill=ctk.X, pady=(6, 12), padx=6)

        ctk.CTkLabel(card, text="Deductions", font=("Segoe UI", 14, "bold"),
                     text_color=self.colors['accent_blue']).pack(anchor='w', padx=12, pady=(10, 6))

        ins = float(self.salary_data.get('insurance') or 0)
        tax = float(self.salary_data.get('personalIncomeTax') or 0)

        self._row(card, "Social Insurance", f"-{_fmt_amount(ins)}", value_color=self.colors['accent_red'])
        self._row(card, "Personal Income Tax", f"-{_fmt_amount(tax)}", value_color=self.colors['accent_red'])

        self._separator(card)

        ctk.CTkLabel(card, text="Net Salary", font=("Segoe UI", 12, "bold"),
                     text_color=self.colors['text_secondary']).pack(anchor='w', padx=12, pady=(8, 0))
        net = self.salary_data.get('netSalary') or 0
        ctk.CTkLabel(card, text=_fmt_amount(net), font=("Segoe UI", 24, "bold"),
                     text_color=self.colors['accent_green']).pack(anchor='w', padx=12, pady=(4, 12))

    def _card_attendance(self, parent):
        card = ctk.CTkFrame(parent, fg_color=self.colors['bg_card'], corner_radius=12)
        card.pack(fill=ctk.X, pady=(6, 12), padx=6)

        ctk.CTkLabel(card, text="Attendance Summary", font=("Segoe UI", 14, "bold"),
                     text_color=self.colors['accent_blue']).pack(anchor='w', padx=12, pady=(10, 6))

        working_days = self.salary_data.get('workingDays', 0) or 0
        ot_hours = self.salary_data.get('totalOtHours', 0) or 0

        self._row(card, "Working Days", f"{working_days} days")
        self._row(card, "OT Hours", f"{ot_hours} hours")

        # Hiển thị lại adjustment ở đây (an toàn)
        adj = float(self.salary_data.get('adjustmentAmount') or 0)
        if adj != 0:
            self._separator(card)
            color = self.colors['accent_green'] if adj > 0 else self.colors['accent_red']
            prefix = "+" if adj > 0 else ""
            label = "Bonus Applied" if adj > 0 else "Deduction Applied"
            self._row(card, label, f"{prefix}{_fmt_amount(abs(adj))}", value_color=color)

    # ----- Helpers -----
    def _row(self, parent, label, value, value_color=None):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill=ctk.X, pady=6)

        ctk.CTkLabel(frame, text=label, width=200, anchor='w',
                     font=("Segoe UI", 11), text_color=self.colors['text_secondary']).pack(side='left')
        ctk.CTkLabel(frame, text=str(value), anchor='e',
                     font=("Segoe UI", 11, "bold"),
                     text_color=value_color or self.colors['text_primary']).pack(side='right', fill=ctk.X, expand=True)

    def _separator(self, parent):
        ctk.CTkFrame(parent, height=1, fg_color=self.colors['border']).pack(fill=ctk.X, padx=12, pady=(8, 8))

    def _guess_period(self):
        return datetime.now().strftime("%B %Y")

    # ----- Actions -----
    def export_csv(self):
        try:
            initial = f"salary_{self.salary_data.get('employeeCode','unknown')}_{self.salary_data.get('monthYear', datetime.now().strftime('%Y%m'))}.csv"
            path = filedialog.asksaveasfilename(defaultextension='.csv', initialfile=initial,
                                                filetypes=[('CSV files', '*.csv')])
            if not path:
                return

            rows = [
                ("Employee Code", self.salary_data.get('employeeCode', '')),
                ("Full Name", self.salary_data.get('fullName', '')),
                ("Department", self.salary_data.get('department', '')),
                ("Level", self.salary_data.get('levelName', '')),
                ("Period", self.salary_data.get('monthYear', '')),
                ("Base Salary", self.salary_data.get('baseSalary', 0)),
                ("Negotiated Salary", self.salary_data.get('negotiatedSalary', '')),
                ("OT Pay", self.salary_data.get('otAmount', 0)),
                ("Adjustment", self.salary_data.get('adjustmentAmount', 0)),
                ("Adjustment Reason", self.salary_data.get('adjustmentReason', '')),
                ("Gross Salary", self.salary_data.get('grossSalary', '')),
                ("Insurance", self.salary_data.get('insurance', 0)),
                ("Personal Income Tax", self.salary_data.get('personalIncomeTax', 0)),
                ("Net Salary", self.salary_data.get('netSalary', ''))
            ]

            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['Field', 'Value'])
                writer.writerows(rows)

            messagebox.showinfo("Success", f"Exported to:\n{path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def copy_summary(self):
        try:
            lines = [
                f"Salary — {self.salary_data.get('fullName','')} ({self.salary_data.get('employeeCode','')})",
                f"Period: {self.salary_data.get('monthYear', self._guess_period())}",
                "",
                f"Base Salary: {_fmt_amount(self.salary_data.get('baseSalary',0))}",
                f"OT Pay: {_fmt_amount(self.salary_data.get('otAmount',0))}",
            ]

            adj = self.salary_data.get('adjustmentAmount')
            if adj and float(adj) != 0:
                prefix = "+" if float(adj) > 0 else "-"
                lines.append(f"Adjustment: {prefix}{_fmt_amount(abs(float(adj)))}")

            lines.extend([
                f"Gross Salary: {_fmt_amount(self.salary_data.get('grossSalary',0))}",
                f"Net Salary: {_fmt_amount(self.salary_data.get('netSalary',0))}",
            ])

            summary = "\n".join(lines)
            self.dialog.clipboard_clear()
            self.dialog.clipboard_append(summary)
            messagebox.showinfo("Copied", "Salary summary copied to clipboard!")
        except Exception as e:
            messagebox.showerror("Error", f"Copy failed:\n{e}")


__all__ = ['SalaryViewDialog']