from screeninfo import get_monitors

def get_scale_factor(base_width=1280):
    try:
        monitor = get_monitors()[0]
        screen_width = monitor.width
        scale = screen_width / base_width
        # Clamp scale to reasonable range
        return max(0.7, min(scale, 1.5))
    except Exception:
        return 1.0

SCALE_FACTOR = get_scale_factor()
 
"""Base dialog class for creating modern styled dialogs."""

import tkinter as tk
from tkinter import messagebox

class BaseDialog:
    """Base class for creating modern styled dialogs"""
    
    def __init__(self, parent, title, size="450x350", color=None, colors=None):
        self.scale = SCALE_FACTOR
        self.colors = colors or self._default_colors()
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        # Scale dialog size
        w, h = [int(int(x) * self.scale) for x in size.split('x')]
        self.dialog.geometry(f"{w}x{h}")
        self.dialog.configure(bg=self.colors['bg_dark'])
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        
        # Center the dialog relative to parent window (safer on laptops / multi-monitor setups)
        # Nếu parent chưa mapping hoặc không tồn tại, fallback về center màn hình
        try:
            self.dialog.update_idletasks()
            parent_win = parent if isinstance(parent, tk.Tk) or isinstance(parent, tk.Toplevel) else getattr(parent, 'root', None)
            if parent_win and parent_win.winfo_ismapped():
                # Lấy tọa độ và kích thước của parent, rồi center dialog trong parent
                px = parent_win.winfo_rootx()
                py = parent_win.winfo_rooty()
                pw = parent_win.winfo_width()
                ph = parent_win.winfo_height()
                # Nếu parent nhỏ hơn dialog, vẫn đặt dialog nằm trên parent (not negative)
                x = px + max(0, (pw - self.dialog.winfo_width()) // 2)
                y = py + max(0, (ph - self.dialog.winfo_height()) // 2)
            else:
                # Fallback: center on screen
                x = (self.dialog.winfo_screenwidth() - self.dialog.winfo_width()) // 2
                y = (self.dialog.winfo_screenheight() - self.dialog.winfo_height()) // 2
            self.dialog.geometry(f"+{x}+{y}")
        except Exception:
            # Best-effort: if anything fails, silently continue
            pass
        
        self.setup_header(title, color)
        self.content = self.setup_content()
    
    def _default_colors(self):
        """Default color scheme if none provided"""
        return {
            'bg_dark': '#0f172a',
            'bg_card': '#1e293b',
            'bg_card_light': '#334155',
            'accent_blue': '#3b82f6',
            'text_primary': '#f8fafc',
            'text_secondary': '#94a3b8',
        }
    
    def setup_header(self, title, color):
        """Setup dialog header"""
        header_color = color or self.colors['accent_blue']
        header = tk.Frame(self.dialog, bg=header_color, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text=title, font=("Segoe UI", int(14*self.scale), "bold"),
            bg=header_color, fg="white").pack(expand=True)
    
    def setup_content(self):
        """Setup content area"""
        content = tk.Frame(self.dialog, bg=self.colors['bg_dark'])
        content.pack(fill=tk.BOTH, expand=True, padx=25, pady=25)
        return content
    
    def create_input_field(self, parent, label, show=None, default_value=""):
        """Create a modern input field"""
        frame = tk.Frame(parent, bg=self.colors['bg_dark'])
        frame.pack(fill=tk.X, pady=8)
        
        tk.Label(frame, text=label, font=("Segoe UI", int(10*self.scale)),
            bg=self.colors['bg_dark'], fg=self.colors['text_secondary']).pack(anchor=tk.W, pady=(0, int(5*self.scale)))
        
        entry = tk.Entry(frame, font=("Segoe UI", int(11*self.scale)),
                bg=self.colors['bg_card'], fg=self.colors['text_primary'],
                insertbackground=self.colors['text_primary'],
                relief=tk.FLAT, bd=0)
        if show:
            entry.config(show=show)
        if default_value:
            entry.insert(0, default_value)
        entry.pack(fill=tk.X, ipady=int(10*self.scale), ipadx=int(10*self.scale))
        
        return entry
    
    def create_buttons(self, confirm_text, confirm_cmd, confirm_color, cancel_text="Cancel"):
        """Create dialog action buttons"""
        btn_frame = tk.Frame(self.content, bg=self.colors['bg_dark'])
        btn_frame.pack(fill=tk.X, pady=(20, 0))
        
        confirm_btn = tk.Button(btn_frame, text=confirm_text, command=confirm_cmd,
             bg=confirm_color, fg="white",
             font=("Segoe UI", int(10*self.scale), "bold"),
             relief=tk.FLAT, cursor="hand2",
             padx=int(30*self.scale), pady=int(10*self.scale))
        confirm_btn.pack(side=tk.LEFT, padx=(0, int(10*self.scale)))
        
        cancel_btn = tk.Button(btn_frame, text=cancel_text, command=self.dialog.destroy,
             bg=self.colors['bg_card_light'], fg=self.colors['text_primary'],
             font=("Segoe UI", int(10*self.scale)),
             relief=tk.FLAT, cursor="hand2",
             padx=int(30*self.scale), pady=int(10*self.scale))
        cancel_btn.pack(side=tk.LEFT)
        
        return confirm_btn, cancel_btn
    
    def show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message, parent=self.dialog)
    
    def show_info(self, message):
        """Show info message"""
        messagebox.showinfo("Information", message, parent=self.dialog)
    
    def show_warning(self, message):
        """Show warning message"""
        messagebox.showwarning("Warning", message, parent=self.dialog)
    
    def close(self):
        """Close the dialog"""
        self.dialog.destroy()