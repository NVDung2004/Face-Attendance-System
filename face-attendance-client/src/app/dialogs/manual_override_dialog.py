import tkinter as tk
from tkinter import messagebox

class ManualOverrideDialog:
    def __init__(self, parent, api_client, colors):
        self.api = api_client
        self.colors = colors
        
        self.win = tk.Toplevel(parent)
        self.win.title("SỬA TAY CHẤM CÔNG")
        self.win.geometry("500x600")
        self.win.configure(bg=colors['bg_dark'])
        self.win.grab_set()

        tk.Label(self.win, text="MÃ NHÂN VIÊN", font=("Arial", 12, "bold"), fg="white", bg=colors['bg_dark']).pack(pady=10)
        self.emp_code = tk.Entry(self.win, width=30, font=("Arial", 12))
        self.emp_code.pack(pady=5)

        tk.Label(self.win, text="NGÀY (YYYY-MM-DD)", font=("Arial", 12, "bold"), fg="white", bg=colors['bg_dark']).pack(pady=10)
        self.date_entry = tk.Entry(self.win, width=30, font=("Arial", 12))
        self.date_entry.insert(0, "2025-11-29")
        self.date_entry.pack(pady=5)

        tk.Label(self.win, text="CHECK-IN (HH:MM)", fg="white", bg=colors['bg_dark']).pack(pady=5)
        self.in_entry = tk.Entry(self.win, width=20)
        self.in_entry.pack()

        tk.Label(self.win, text="CHECK-OUT (HH:MM)", fg="white", bg=colors['bg_dark']).pack(pady=5)
        self.out_entry = tk.Entry(self.win, width=20)
        self.out_entry.pack()

        tk.Label(self.win, text="TRẠNG THÁI", fg="white", bg=colors['bg_dark']).pack(pady=10)
        self.status_var = tk.StringVar(value="FULL_TIME")
        tk.OptionMenu(self.win, self.status_var, "ON_TIME", "LATE", "LEAVE", "FULL_TIME", "LATE_EARLY_LEAVE").pack()

        tk.Label(self.win, text="LÝ DO", fg="white", bg=colors['bg_dark']).pack(pady=10)
        self.reason_entry = tk.Entry(self.win, width=50)
        self.reason_entry.insert(0, "Sửa tay bởi Admin")
        self.reason_entry.pack(pady=5)

        tk.Button(self.win, text="GỬI", bg="#00ff00", fg="black", font=("Arial", 12, "bold"),
                  command=self.submit).pack(pady=20)

    def submit(self):
        payload = {
            "employeeCode": self.emp_code.get(),
            "date": self.date_entry.get(),
            "status": self.status_var.get(),
            "reason": self.reason_entry.get()
        }
        if self.in_entry.get().strip():
            payload["checkInTime"] = self.in_entry.get()
        if self.out_entry.get().strip():
            payload["checkOutTime"] = self.out_entry.get()

        result = self.api.manual_override(**payload)
        if result:
            messagebox.showinfo("Thành công", "Đã sửa chấm công thành công!")
            self.win.destroy()