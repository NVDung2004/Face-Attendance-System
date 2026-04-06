"""Manual Override Dialog - Modern Clean UI"""

from screeninfo import get_monitors
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import date


def get_scale_factor(base_width=1280):
    try:
        monitor = get_monitors()[0]
        scale = min(monitor.width / base_width, monitor.height / 900)
        return max(0.6, min(scale, 1.2))
    except:
        return 1.0

SCALE_FACTOR = get_scale_factor()


class ManualOverrideDialog:
    # Status mapping: Display Name -> Enum Value
    STATUS_DISPLAY = {
        "On Time": "ON_TIME",
        "Full Time": "FULL_TIME",
        "Late": "LATE",
        "Early Leave": "EARLY_LEAVE",
        "Late & Early Leave": "LATE_EARLY_LEAVE"
    }
    
    # Reverse mapping for display
    STATUS_TO_DISPLAY = {v: k for k, v in STATUS_DISPLAY.items()}
    
    def __init__(self, parent, api_client, colors):
        self.scale = SCALE_FACTOR
        self.api = api_client
        self.colors = colors
        self.is_maximized = False
        
        self.bg_color = "#1a1f2e"
        self.card_color = "#2a3142"
        self.input_bg = "#252b3b"
        self.text_primary = "#f1f5f9"
        self.text_secondary = "#94a3b8"
        self.border_color = "#3b4559"
        self.accent_blue = "#4a9eff"
        self.accent_green = "#10b981"
        self.accent_orange = "#f59e0b"
        self.accent_red = "#ef4444"
        
        self.win = tk.Toplevel(parent)
        self.win.title("Manual Attendance Override")
        
        w, h = int(1100 * self.scale), int(580 * self.scale)
        self.default_geometry = f"{w}x{h}"
        self.win.geometry(self.default_geometry)
        
        self.win.configure(bg=self.bg_color)
        #  BỎ transient và grab_set để cho phép mở nhiều dialog
        # self.win.transient(parent)
        # self.win.grab_set()
        
        self.win.update_idletasks()
        x = (self.win.winfo_screenwidth() // 2) - (self.win.winfo_width() // 2)
        y = (self.win.winfo_screenheight() // 2) - (self.win.winfo_height() // 2)
        self.win.geometry(f"+{x}+{y}")

        # Maximize button
        btn_max = tk.Button(self.win, text="[ ]", font=("Segoe UI", 10), 
                           bg=self.bg_color, fg=self.text_secondary, bd=0, relief=tk.FLAT, 
                           cursor="hand2", command=self.toggle_maximize,
                           activebackground=self.bg_color, activeforeground=self.accent_blue)
        btn_max.place(relx=0.98, rely=0.01, anchor="ne")

        # Main layout
        self.paned_window = tk.PanedWindow(self.win, orient=tk.HORIZONTAL, 
                                           bg=self.bg_color, sashwidth=int(4*self.scale))
        self.paned_window.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left Panel
        self.left_frame = tk.Frame(self.paned_window, bg=self.bg_color)
        self.paned_window.add(self.left_frame, minsize=int(720*self.scale))
        self.setup_left_panel()

        # Right Panel
        self.right_container = tk.Frame(self.paned_window, bg=self.card_color)
        self.paned_window.add(self.right_container, minsize=int(360*self.scale))
        
        self.right_canvas = tk.Canvas(self.right_container, bg=self.card_color, highlightthickness=0)
        self.right_scrollbar = tk.Scrollbar(self.right_container, orient="vertical", 
                                            command=self.right_canvas.yview)
        self.right_frame = tk.Frame(self.right_canvas, bg=self.card_color)
        
        self.right_frame.bind("<Configure>", 
                             lambda e: self.right_canvas.configure(scrollregion=self.right_canvas.bbox("all")))
        self.right_canvas.create_window((0, 0), window=self.right_frame, anchor="nw")
        self.right_canvas.configure(yscrollcommand=self.right_scrollbar.set)
        
        self.right_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.right_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.right_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        self.setup_right_panel()
        self.load_late_list()

    def toggle_maximize(self):
        if not self.is_maximized:
            self.win.state('zoomed')
            self.is_maximized = True
        else:
            self.win.state('normal')
            self.win.geometry(self.default_geometry)
            self.is_maximized = False

    def _on_mousewheel(self, event):
        try:
            if self.right_canvas.winfo_exists():
                self.right_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        except tk.TclError:
            pass  # Canvas was destroyed, ignore event

    def setup_left_panel(self):
        # Filter bar
        filter_frame = tk.Frame(self.left_frame, bg=self.bg_color)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        tk.Label(filter_frame, text="Date:", fg=self.text_primary, bg=self.bg_color, 
                font=("Segoe UI", int(11*self.scale), "bold")).pack(side=tk.LEFT, padx=int(5*self.scale))
        
        self.filter_date_entry = tk.Entry(filter_frame, width=int(14*self.scale), 
                                          font=("Segoe UI", int(11*self.scale)),
                                          bg=self.input_bg, fg=self.text_primary, 
                                          insertbackground=self.accent_blue,
                                          relief=tk.FLAT, bd=6)
        self.filter_date_entry.insert(0, str(date.today()))
        self.filter_date_entry.pack(side=tk.LEFT, padx=5)
        self.filter_date_entry.bind('<Return>', lambda event: self.load_late_list())

        tk.Button(filter_frame, text="🔍 Load", command=self.load_late_list,
                 bg=self.accent_blue, fg="#ffffff", relief=tk.FLAT, 
                 font=("Segoe UI", int(10*self.scale), "bold"), padx=int(15*self.scale), 
                 pady=int(6*self.scale), cursor="hand2",
                 activebackground="#3b8de8", activeforeground="#ffffff").pack(side=tk.LEFT, padx=int(5*self.scale))

        self.only_late_var = tk.BooleanVar(value=False)
        tk.Checkbutton(filter_frame, text=" Issues Only", variable=self.only_late_var,
                      command=self.load_late_list, font=("Segoe UI", int(10*self.scale)),
                      bg=self.bg_color, fg=self.text_primary, selectcolor=self.card_color,
                      activebackground=self.bg_color, activeforeground=self.accent_orange).pack(side=tk.LEFT, padx=int(10*self.scale))

        # Treeview - FIXED: Thêm cột check-out
        columns = ("emp_code", "name", "check_in", "check_out", "status")
        self.tree = ttk.Treeview(self.left_frame, columns=columns, show='headings', 
                                height=int(16*self.scale))
        self.tree.heading("emp_code", text="Employee ID")
        self.tree.heading("name", text="Full Name")
        self.tree.heading("check_in", text="Check-in")
        self.tree.heading("check_out", text="Check-out")
        self.tree.heading("status", text="Status")
        
        self.tree.column("emp_code", width=int(140*self.scale), anchor="w")
        self.tree.column("name", width=int(180*self.scale), anchor="w")
        self.tree.column("check_in", width=int(90*self.scale), anchor="center")
        self.tree.column("check_out", width=int(90*self.scale), anchor="center")
        self.tree.column("status", width=int(150*self.scale), anchor="w")
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", 
                       background=self.card_color, 
                       foreground=self.text_primary,
                       fieldbackground=self.card_color,
                       font=("Segoe UI", int(10*self.scale)), 
                       rowheight=int(32*self.scale))
        style.configure("Treeview.Heading",
                       background=self.input_bg,
                       foreground=self.text_secondary,
                       font=("Segoe UI", int(10*self.scale), "bold"))
        style.map("Treeview", background=[("selected", self.accent_blue)])

        scrollbar = tk.Scrollbar(self.left_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

    def setup_right_panel(self):
        # Header with icon
        header_frame = tk.Frame(self.right_frame, bg=self.card_color)
        header_frame.pack(pady=int(20*self.scale), padx=int(20*self.scale), fill=tk.X)
        
        tk.Label(header_frame, text="✏️", font=("Segoe UI", int(20*self.scale)), 
                bg=self.card_color, fg=self.text_primary).pack(side=tk.LEFT, padx=(0, int(10*self.scale)))
        
        tk.Label(header_frame, text="Edit Attendance", 
                font=("Segoe UI", int(16*self.scale), "bold"), 
                bg=self.card_color, fg=self.text_primary).pack(side=tk.LEFT)

        # Divider
        tk.Frame(self.right_frame, bg=self.border_color, height=1).pack(fill=tk.X, padx=int(20*self.scale))

        # Form
        form = tk.Frame(self.right_frame, bg=self.card_color)
        form.pack(padx=int(20*self.scale), pady=int(15*self.scale), fill=tk.BOTH, expand=True)

        # Employee info (read-only style)
        self.create_info_field(form, " Employee ID", "emp_code")
        self.create_info_field(form, " Date", "date_entry")
        
        # Divider
        tk.Frame(form, bg=self.border_color, height=1).pack(fill=tk.X, pady=int(15*self.scale))
        
        # Time fields (editable)
        self.create_time_field(form, "🕐 Check-in Time", "in_entry", "HH:MM (optional)")
        self.create_time_field(form, "🕐 Check-out Time", "out_entry", "HH:MM (optional)")
        
        tk.Label(form, text=" Leave empty to keep original time", 
                font=("Segoe UI", int(9*self.scale), "italic"), bg=self.card_color, 
                fg=self.text_secondary).pack(anchor="w", pady=(0, int(10*self.scale)))

        # Status dropdown - IMPROVED
        tk.Label(form, text=" New Status", font=("Segoe UI", int(11*self.scale), "bold"), 
                bg=self.card_color, fg=self.text_primary).pack(anchor="w", pady=(int(10*self.scale), int(5*self.scale)))
        
        status_frame = tk.Frame(form, bg=self.input_bg)
        status_frame.pack(fill=tk.X, pady=int(5*self.scale))
        
        self.status_var = tk.StringVar(value="Full Time")
        status_display_options = list(self.STATUS_DISPLAY.keys())
        
        # Custom styled combobox
        style = ttk.Style()
        style.configure("Custom.TCombobox",
                       fieldbackground=self.input_bg,
                       background=self.input_bg,
                       foreground=self.text_primary,
                       arrowcolor=self.accent_blue,
                       borderwidth=0,
                       relief=tk.FLAT)
        
        self.status_combo = ttk.Combobox(status_frame, textvariable=self.status_var, 
                                        values=status_display_options,
                                        state="readonly",
                                        font=("Segoe UI", int(11*self.scale)),
                                        style="Custom.TCombobox")
        self.status_combo.pack(fill=tk.X, padx=int(10*self.scale), pady=int(8*self.scale))

        # Reason field - IMPROVED
        tk.Label(form, text="📝 Reason", font=("Segoe UI", int(11*self.scale), "bold"), 
                bg=self.card_color, fg=self.text_primary).pack(anchor="w", pady=(int(15*self.scale), int(5*self.scale)))
        
        reason_frame = tk.Frame(form, bg=self.input_bg)
        reason_frame.pack(fill=tk.X, pady=int(5*self.scale))
        
        self.reason_entry = tk.Entry(reason_frame, font=("Segoe UI", int(11*self.scale)),
                                    bg=self.input_bg, fg=self.text_primary, 
                                    insertbackground=self.text_primary, relief=tk.FLAT, bd=0)
        self.reason_entry.pack(fill=tk.X, padx=int(10*self.scale), pady=int(8*self.scale))
        self.reason_entry.insert(0, "Admin Authorization")

        # Submit button - IMPROVED
        btn_frame = tk.Frame(self.right_frame, bg=self.card_color)
        btn_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=int(20*self.scale), padx=int(20*self.scale))

        # Buttons container - STACKED VERTICALLY
        buttons_container = tk.Frame(btn_frame, bg=self.card_color)
        buttons_container.pack(fill=tk.X)

        # Save button
        save_btn = tk.Button(buttons_container, text="💾 Save Changes", 
                              bg=self.accent_green, fg="#ffffff",
                              font=("Segoe UI", int(12*self.scale), "bold"), 
                              relief=tk.FLAT, pady=int(16*self.scale), 
                              cursor="hand2",
                              activebackground="#059669", 
                              activeforeground="#ffffff",
                              command=self.submit)
        save_btn.pack(side=tk.TOP, fill=tk.X, expand=False, pady=(0, int(8*self.scale)))
        
        # Hover effect for save
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg="#059669"))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.accent_green))

        # Delete button - FULL WIDTH, MORE VISIBLE
        delete_btn = tk.Button(buttons_container, text="🗑️  DELETE ATTENDANCE LOG", 
                               bg=self.accent_red, fg="#ffffff",
                               font=("Segoe UI", int(12*self.scale), "bold"), 
                               relief=tk.FLAT, pady=int(16*self.scale), 
                               cursor="hand2",
                               activebackground="#dc2626", 
                               activeforeground="#ffffff",
                               command=self.delete_log)
        delete_btn.pack(side=tk.TOP, fill=tk.X, expand=False)
        
        # Hover effect for delete
        delete_btn.bind("<Enter>", lambda e: delete_btn.config(bg="#dc2626"))
        delete_btn.bind("<Leave>", lambda e: delete_btn.config(bg=self.accent_red))

    def create_info_field(self, parent, label_text, attr_name):
        """Create read-only info field with icon"""
        label_frame = tk.Frame(parent, bg=self.card_color)
        label_frame.pack(anchor="w", pady=(int(8*self.scale), int(3*self.scale)), fill=tk.X)
        
        tk.Label(label_frame, text=label_text, font=("Segoe UI", int(11*self.scale), "bold"), 
                bg=self.card_color, fg="#e2e8f0").pack(side=tk.LEFT)
        
        entry_frame = tk.Frame(parent, bg="#353b4d")  # Lighter background for better contrast
        entry_frame.pack(fill=tk.X, pady=int(3*self.scale))
        
        #  FIX: Dùng Text widget thay vì Entry để hiển thị readonly tốt hơn
        entry = tk.Text(entry_frame, font=("Segoe UI", int(12*self.scale), "bold"), 
                       bg="#353b4d", fg="#ffffff",  # Brighter white text
                       relief=tk.FLAT, bd=0, height=1, wrap=tk.NONE)
        entry.pack(fill=tk.X, padx=int(10*self.scale), pady=int(8*self.scale))
        
        # Disable editing nhưng vẫn hiển thị text
        entry.bind("<Key>", lambda e: "break")
        entry.bind("<Button-1>", lambda e: entry.focus_set())
        
        setattr(self, attr_name, entry)
    
    def create_time_field(self, parent, label_text, attr_name, placeholder):
        """Create editable time field"""
        label_frame = tk.Frame(parent, bg=self.card_color)
        label_frame.pack(anchor="w", pady=(int(8*self.scale), int(3*self.scale)), fill=tk.X)
        
        tk.Label(label_frame, text=label_text, font=("Segoe UI", int(11*self.scale), "bold"), 
                bg=self.card_color, fg="#e2e8f0").pack(side=tk.LEFT)
        
        entry_frame = tk.Frame(parent, bg="#353b4d", highlightthickness=1, highlightbackground=self.border_color)
        entry_frame.pack(fill=tk.X, pady=int(3*self.scale))
        
        entry = tk.Entry(entry_frame, font=("Segoe UI", int(12*self.scale)), 
                        bg="#353b4d", fg="#ffffff",  # Brighter white text
                        insertbackground=self.accent_blue,
                        relief=tk.FLAT, bd=0)
        entry.pack(fill=tk.X, padx=int(10*self.scale), pady=int(8*self.scale))
        
        # Placeholder text
        entry.insert(0, placeholder)
        entry.config(fg="#94a3b8")  # Lighter gray for placeholder
        
        def on_focus_in(event):
            if entry.get() == placeholder:
                entry.delete(0, tk.END)
                entry.config(fg="#ffffff")  # White text when typing
        
        def on_focus_out(event):
            if not entry.get():
                entry.insert(0, placeholder)
                entry.config(fg="#94a3b8")
        
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)
        
        setattr(self, attr_name, entry)

    def load_late_list(self):
        selected_date = self.filter_date_entry.get().strip()
        
        for item in self.tree.get_children():
            self.tree.delete(item)

        logs = []
        if hasattr(self.api, 'get_logs_by_date'):
            logs = self.api.get_logs_by_date(selected_date)
        elif selected_date == str(date.today()):
            try:
                import requests
                url = f"{self.api.BASE_URL}/attendance/today-summary"
                resp = requests.get(url, headers=self.api._get_headers())
                if resp.status_code == 200:
                    logs = resp.json()
            except:
                pass
        
        for log in logs:
            log_date = log.get('workDate', '')
            status = log.get('attendanceStatus', 'UNKNOWN')
            
            if str(log_date) != selected_date:
                continue

            if self.only_late_var.get():
                if status not in ['LATE', 'EARLY_LEAVE', 'LATE_EARLY_LEAVE', 'ABSENT']:
                    continue

            check_in = log.get('checkInTime', '')
            if check_in and 'T' in check_in:
                check_in = check_in.split('T')[1][:5]
            
            check_out = log.get('checkOutTime', '')
            if check_out and 'T' in check_out:
                check_out = check_out.split('T')[1][:5]

            self.tree.insert("", "end", values=(
                log.get('employeeCode'),
                log.get('fullName'),
                check_in if check_in else "--:--",
                check_out if check_out else "--:--",
                status
            ))

    def on_row_select(self, event):
        selected_items = self.tree.selection()
        if not selected_items:
            return

        item = selected_items[0]
        values = self.tree.item(item, "values")
        
        emp_code = values[0]
        check_in = values[2]
        check_out = values[3]
        status = values[4]

        # Update employee code (Text widget)
        self.emp_code.delete("1.0", tk.END)
        self.emp_code.insert("1.0", emp_code)

        # Update date (Text widget)
        self.date_entry.delete("1.0", tk.END)
        self.date_entry.insert("1.0", self.filter_date_entry.get())

        # Update check-in time
        self.in_entry.delete(0, tk.END)
        if check_in != "--:--":
            self.in_entry.insert(0, check_in)
            self.in_entry.config(fg=self.text_primary)

        # Update check-out time
        self.out_entry.delete(0, tk.END)
        if check_out and check_out != "--:--":
            self.out_entry.insert(0, check_out)
            self.out_entry.config(fg=self.text_primary)

        # Set status using display name
        display_status = self.STATUS_TO_DISPLAY.get(status, "Full Time")
        self.status_var.set(display_status)
        
        # Auto-fill reason based on status
        if "LATE" in status:
            self.reason_entry.delete(0, tk.END)
            self.reason_entry.insert(0, "Authorized Late Arrival")
        elif "EARLY" in status:
            self.reason_entry.delete(0, tk.END)
            self.reason_entry.insert(0, "Early Leave Approved")
        else:
            self.reason_entry.delete(0, tk.END)
            self.reason_entry.insert(0, "Admin Authorization")
        
        self.right_canvas.yview_moveto(0)

    def submit(self):
        # Get values from Text widgets (no need to change state)
        emp_code = self.emp_code.get("1.0", tk.END).strip()
        date_val = self.date_entry.get("1.0", tk.END).strip()
        status_display = self.status_var.get()
        reason_val = self.reason_entry.get().strip()
        
        # Convert display name to enum value
        status_val = self.STATUS_DISPLAY.get(status_display, "FULL_TIME")
        
        if not emp_code:
            messagebox.showwarning("Missing Info", "Please select an employee from the list!")
            return

        # Get time values
        check_in = None
        in_val = self.in_entry.get().strip()
        if in_val and in_val != "--:--" and in_val != "HH:MM (optional)":
            check_in = in_val
            
        check_out = None
        out_val = self.out_entry.get().strip()
        if out_val and out_val != "None" and out_val != "HH:MM (optional)":
            check_out = out_val

        # Validation: Check if status requires checkout
        requires_checkout = status_val in ["FULL_TIME", "EARLY_LEAVE", "LATE_EARLY_LEAVE"]
        if requires_checkout and not check_out:
            messagebox.showerror("Validation Error", 
                f"Status '{status_display}' requires check-out time!\n\n"
                "Please enter check-out time or choose 'On Time' or 'Late' status.")
            return

        confirm_msg = (f"Confirm attendance override?\n\n"
                      f" Employee: {emp_code}\n"
                      f" Date: {date_val}\n"
                      f" New Status: {status_display}\n"
                      f"🕐 Check-in: {check_in or 'No change'}\n"
                      f"🕐 Check-out: {check_out or 'No change'}\n"
                      f"📝 Reason: {reason_val}")
        
        if not messagebox.askyesno("Confirm Override", confirm_msg):
            return

        try:
            result = self.api.manual_override(
                employee_code=emp_code,
                date=date_val,
                check_in_time=check_in,
                check_out_time=check_out,
                status=status_val,
                reason=reason_val
            )

            if result:
                messagebox.showinfo(" Success", 
                    f"Attendance updated successfully!\n\n"
                    f"Employee: {emp_code}\n"
                    f"Status: {status_display}")
                self.load_late_list()
            else:
                messagebox.showerror(" Error", "Failed to update attendance")
                
        except Exception as e:
            error_msg = str(e)
            if "requires check-out time" in error_msg.lower():
                messagebox.showerror(" Validation Error", error_msg)
            else:
                messagebox.showerror(" Error", f"Failed to update:\n{error_msg}")

    def delete_log(self):
        """Delete attendance override record for selected employee and date"""
        # Get values from Text widgets
        emp_code = self.emp_code.get("1.0", tk.END).strip()
        date_val = self.date_entry.get("1.0", tk.END).strip()
        
        if not emp_code or not date_val:
            messagebox.showwarning(" Missing Info", "Please select an employee from the list first!")
            return

        # Confirm deletion
        confirm_msg = (f" DELETE OVERRIDE RECORD?\n\n"
                      f"This will remove the manual override:\n\n"
                      f" Employee: {emp_code}\n"
                      f" Date: {date_val}\n\n"
                      f"The attendance log will remain intact.\n\n"
                      f"Are you sure you want to continue?")
        
        if not messagebox.askyesno(" Confirm Deletion", confirm_msg, icon='warning'):
            return

        try:
            # Call API to delete log
            result = self.api.delete_attendance_log(emp_code, date_val)
            
            if result:
                messagebox.showinfo(" Deleted", 
                    f"Attendance log deleted successfully!\n\n"
                    f"Employee: {emp_code}\n"
                    f"Date: {date_val}")
                
                # Clear form
                self.emp_code.delete("1.0", tk.END)
                self.date_entry.delete("1.0", tk.END)
                self.in_entry.delete(0, tk.END)
                self.out_entry.delete(0, tk.END)
                self.status_var.set("Full Time")
                self.reason_entry.delete(0, tk.END)
                self.reason_entry.insert(0, "Admin Authorization")
                
                # Reload list
                self.load_late_list()
            else:
                messagebox.showerror(" Error", "Failed to delete override record")
                
        except Exception as e:
            messagebox.showerror(" Error", f"Failed to delete:\n{str(e)}")
