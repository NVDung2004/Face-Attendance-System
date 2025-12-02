import tkinter as tk
from tkinter import messagebox

class DeleteLogDialog:
    def __init__(self, parent, api_client, colors):
        self.api = api_client
        self.win = tk.Toplevel(parent)
        self.win.title("XÓA LOG CHẤM CÔNG")
        self.win.geometry("400x300")
        self.win.configure(bg="#1a1a1a")
        self.win.grab_set()

        tk.Label(self.win, text="MÃ NHÂN VIÊN", fg="white", bg="#1a1a1a", font=("Arial", 14)).pack(pady=20)
        self.entry_code = tk.Entry(self.win, font=("Arial", 14), width=20)
        self.entry_code.pack(pady=10)

        tk.Label(self.win, text="NGÀY (YYYY-MM-DD)", fg="white", bg="#1a1a1a").pack(pady=10)
        self.entry_date = tk.Entry(self.win, width=20)
        self.entry_date.insert(0, "2025-11-29")
        self.entry_date.pack(pady=10)

        tk.Button(self.win, text="XÓA VĨNH VIỄN", bg="#ff0000", fg="white", font=("Arial", 14, "bold"),
                  command=self.delete).pack(pady=20)

    def delete(self):
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn xóa log này?"):
            ok = self.api.delete_attendance_log(self.entry_code.get(), self.entry_date.get())
            if ok:
                messagebox.showinfo("Thành công", "Đã xóa log!")
                self.win.destroy()