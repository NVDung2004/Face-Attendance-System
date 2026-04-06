"""Authentication dialogs - Modern Clean UI"""

import customtkinter as ctk
from tkinter import messagebox

class AuthDialogs:
    """Authentication dialogs with modern clean UI"""
    
    def __init__(self, main_app):
        self.main_app = main_app
        self.colors = main_app.colors
    
    def employee_login(self):
        self._show_login_dialog(
            title="EMPLOYEE LOGIN",
            subtitle="Enter your credentials",
            is_admin=False
        )
        
    def admin_login(self):
        self._show_login_dialog(
            title="ADMIN LOGIN",
            subtitle="Administrator access",
            is_admin=True
        )
    
    def _show_login_dialog(self, title, subtitle, is_admin):
        dialog = ctk.CTkToplevel(self.main_app.root)
        dialog.title("Login")
        dialog.geometry("420x550")  #  GIẢM: 500x620 → 420x550
        dialog.resizable(False, False)
        dialog.transient(self.main_app.root)
        dialog.grab_set()
        
        bg_color = "#1c2128"
        card_color = "#2d333b"
        input_bg = "#22272e"
        text_primary = "#f0f6fc"
        text_secondary = "#8b949e"
        border_color = "#30363d"
        accent_blue = "#58a6ff"
        accent_green = "#238636"
        
        dialog.configure(fg_color=bg_color)
        
        # Center window với kích thước mới
        dialog.update_idletasks()
        try:
            x = (dialog.winfo_screenwidth() - 420) // 2  #  Update: 500 → 420
            y = (dialog.winfo_screenheight() - 550) // 2  #  Update: 620 → 550
            dialog.geometry(f"+{x}+{y}")
        except:
            pass

        ctk.CTkFrame(dialog, fg_color=accent_blue, height=3, corner_radius=0).pack(fill="x")

        #  GIẢM padding top bar
        top_bar = ctk.CTkFrame(dialog, fg_color="transparent", height=50)  # 60 → 50
        top_bar.pack(fill="x", padx=20, pady=(12, 0))  # 25 → 20, 18 → 12
        top_bar.pack_propagate(False)
        
        btn_back = ctk.CTkButton(top_bar, text="← Back", width=90, height=36,  # 100,40 → 90,36
                                fg_color=card_color, hover_color="#373e47",
                                text_color=text_primary, font=("Segoe UI", 12, "bold"),  # 13 → 12
                                corner_radius=8, anchor="center", command=dialog.destroy)
        btn_back.pack(side="left")

        #  GIẢM header size
        header_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        header_frame.pack(fill="x", pady=(15, 20))  # (20, 30) → (15, 20)
        
        #  Icon nhỏ hơn
        icon_bg = ctk.CTkFrame(header_frame, width=80, height=80, corner_radius=40,  # 100x100 → 80x80
                            fg_color=card_color, border_width=2, border_color=accent_blue)  # 3 → 2
        icon_bg.pack()
        icon_bg.pack_propagate(False)
        
        icon_text = "A" if is_admin else "E"
        ctk.CTkLabel(icon_bg, text=icon_text, font=("Segoe UI", 32, "bold"),  # 40 → 32
                    text_color=accent_blue).place(relx=0.5, rely=0.5, anchor="center")
        
        #  Title nhỏ hơn
        ctk.CTkLabel(header_frame, text=title, font=("Segoe UI", 20, "bold"),  # 24 → 20
                    text_color=text_primary).pack(pady=(16, 6))  # (22, 8) → (16, 6)
        
        ctk.CTkLabel(header_frame, text=subtitle, font=("Segoe UI", 12),  # 14 → 12
                    text_color=text_secondary).pack()

        #  Form padding nhỏ hơn
        form_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=45)  # 60 → 45

        id_label_text = "Admin ID" if is_admin else "Employee Code"
        
        ctk.CTkLabel(form_frame, text=id_label_text, font=("Segoe UI", 11, "bold"),  # 12 → 11
                    text_color=text_secondary, anchor="w").pack(fill="x", pady=(0, 6))  # 8 → 6
        
        #  Input nhỏ hơn
        entry_id = ctk.CTkEntry(form_frame, height=46, font=("Segoe UI", 13),  # 52,14 → 46,13
                            placeholder_text=f"Enter {id_label_text.lower()}",
                            fg_color=input_bg, border_width=1, border_color=border_color,
                            corner_radius=8, text_color=text_primary, 
                            placeholder_text_color="#6e7681")
        entry_id.pack(fill="x", pady=(0, 16))  # 20 → 16
        entry_id.focus()

        ctk.CTkLabel(form_frame, text="Password", font=("Segoe UI", 11, "bold"),  # 12 → 11
                    text_color=text_secondary, anchor="w").pack(fill="x", pady=(0, 6))  # 8 → 6
        
        entry_pass = ctk.CTkEntry(form_frame, height=46, font=("Segoe UI", 13),  # 52,14 → 46,13
                                placeholder_text="Enter password", show="*",
                                fg_color=input_bg, border_width=1, border_color=border_color,
                                corner_radius=8, text_color=text_primary, 
                                placeholder_text_color="#6e7681")
        entry_pass.pack(fill="x", pady=(0, 24))  # 35 → 24

        def do_login(event=None):
            user_id = entry_id.get().strip()
            password = entry_pass.get().strip()
            
            if not user_id or not password:
                messagebox.showwarning("Warning", "Please fill in all fields", parent=dialog)
                return
            
            btn_login.configure(state="disabled", text="Signing in...")
            dialog.update()
            
            success = False
            if is_admin:
                success = self.main_app.api_client.login_admin(user_id, password)
            else:
                success = self.main_app.api_client.login_employee(user_id, password)

            if success:
                if is_admin: self.main_app.admin_logged_in = True
                else: self.main_app.employee_logged_in = True
                
                self.main_app.update_login_status()
                
                if hasattr(self.main_app, 'left_panel'):
                    self.main_app.left_panel.update_ui_state()
                
                name = getattr(self.main_app.api_client, 'full_name', 'User')
                messagebox.showinfo("Success", f"Welcome, {name}", parent=self.main_app.root)
                dialog.destroy()
            else:
                btn_login.configure(state="normal", text="SIGN IN")
                messagebox.showerror("Login Failed", "Invalid ID or Password", parent=dialog)

        #  Button nhỏ hơn
        btn_login = ctk.CTkButton(form_frame, text="SIGN IN", height=46,  # 52 → 46
                                font=("Segoe UI", 14, "bold"),  # 15 → 14
                                fg_color=accent_green, hover_color="#2ea043",
                                text_color="#ffffff", corner_radius=8,
                                command=do_login)
        btn_login.pack(fill="x")

        btn_cancel = ctk.CTkButton(form_frame, text="Cancel", height=38,  # 42 → 38
                                font=("Segoe UI", 11),  # 12 → 11
                                fg_color="transparent", text_color=text_secondary,
                                hover_color=card_color, corner_radius=8,
                                command=dialog.destroy)
        btn_cancel.pack(fill="x", pady=(12, 0))  # 14 → 12

        entry_id.bind('<Return>', lambda e: entry_pass.focus())
        entry_pass.bind('<Return>', do_login)
        dialog.bind('<Escape>', lambda e: dialog.destroy())

    def logout(self):
        if (self.main_app.admin_logged_in or 
            self.main_app.employee_logged_in or 
            getattr(self.main_app.api_client, 'access_token', None)):
            
            if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
                # Optional debug
                try:
                    if getattr(self.main_app, 'debug_left_panel', False):
                        print("[LeftPanel DEBUG] AuthDialogs.logout: confirmed by user")
                except Exception:
                    pass

                # Perform logout state changes
                try:
                    self.main_app.api_client.logout()
                except Exception:
                    pass
                self.main_app.admin_logged_in = False
                self.main_app.employee_logged_in = False
                self.main_app.update_login_status()

                # Reset user info safely
                try:
                    self.main_app.user_info_panel.reset_user_info()
                except Exception:
                    pass

                # Ensure left panel updates and layout settles so the UI is visible
                try:
                    if hasattr(self.main_app, 'left_panel'):
                        self.main_app.left_panel.update_ui_state()
                        root = getattr(self.main_app, 'root', None)
                        if root:
                            # give layout a moment then reset scroll and run stronger footer fallback
                            root.after(20, self.main_app.left_panel._reset_scroll_to_top)
                            root.after(80, lambda: self.main_app.left_panel._ensure_footer_visible(retries=3, delay=60))
                        else:
                            self.main_app.left_panel._reset_scroll_to_top()
                            self.main_app.left_panel._ensure_footer_visible(retries=3, delay=60)
                except Exception:
                    pass

                messagebox.showinfo("Logout", "Logged out successfully")
        else:
            messagebox.showinfo("Info", "You are not logged in")
