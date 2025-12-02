"""Header component with logo, title, status badges and shift time - FIXED"""

import tkinter as tk
from threading import Thread
from ..utils import UIHelpers

class HeaderComponent:
    """Header component with logo, title, status badges and shift time display"""
    
    def __init__(self, parent, colors):
        self.colors = colors
        self.current_shift_start = "08:00"  # Default fallback
        self.current_shift_end = "17:00"
        self.api_client = None  # Will be set by main_app
        self.loading_attempted = False
        self.setup_header(parent)
    
    def setup_header(self, parent):
        """Setup modern header with shift time"""
        header = tk.Frame(parent, bg=self.colors['bg_card'], height=80)
        header.pack(fill=tk.X, padx=20, pady=20)
        header.pack_propagate(False)
        
        # Left - Logo and title
        left_header = tk.Frame(header, bg=self.colors['bg_card'])
        left_header.pack(side=tk.LEFT, fill=tk.Y, padx=20)
        
        self.logo = UIHelpers.create_logo(50)
        if self.logo:
            logo_label = tk.Label(left_header, image=self.logo, bg=self.colors['bg_card'])
            logo_label.pack(side=tk.LEFT, padx=(0, 15))
        
        title_frame = tk.Frame(left_header, bg=self.colors['bg_card'])
        title_frame.pack(side=tk.LEFT, fill=tk.Y, pady=10)
        
        title = tk.Label(title_frame, text="FACE ATTENDANCE", 
                        font=("Segoe UI", 20, "bold"), 
                        bg=self.colors['bg_card'], fg=self.colors['text_primary'])
        title.pack(anchor=tk.W)
        
        subtitle = tk.Label(title_frame, text="Smart Check-in System", 
                           font=("Segoe UI", 10), 
                           bg=self.colors['bg_card'], fg=self.colors['text_muted'])
        subtitle.pack(anchor=tk.W)
        
        # Center - Shift Time Display
        center_header = tk.Frame(header, bg=self.colors['bg_card'])
        center_header.pack(side=tk.LEFT, fill=tk.Y, padx=20, pady=15)
        
        # Shift time badge - show default initially
        self.shift_time_badge = tk.Label(center_header, 
                                        text=f"Shift: {self.current_shift_start} - {self.current_shift_end}", 
                                        font=("Segoe UI", 10, "bold"),
                                        bg=self.colors['accent_purple'], 
                                        fg="white",
                                        padx=15, pady=6)
        self.shift_time_badge.pack()
        
        # Last updated time
        self.shift_updated_label = tk.Label(center_header, 
                                           text="Default schedule", 
                                           font=("Segoe UI", 8),
                                           bg=self.colors['bg_card'], 
                                           fg=self.colors['text_muted'])
        self.shift_updated_label.pack(pady=(2, 0))
        
        # Right - Status badges
        right_header = tk.Frame(header, bg=self.colors['bg_card'])
        right_header.pack(side=tk.RIGHT, fill=tk.Y, padx=20, pady=15)
        
        # Camera status badge
        self.camera_badge = tk.Label(right_header, text="Camera Detecting...", 
                                    font=("Segoe UI", 9, "bold"),
                                    bg=self.colors['accent_orange'], fg="white",
                                    padx=12, pady=4)
        self.camera_badge.pack(side=tk.LEFT, padx=5)
        
        # Login status badge
        self.login_badge = tk.Label(right_header, text="Not logged in", 
                                   font=("Segoe UI", 9, "bold"),
                                   bg=self.colors['bg_card_light'], fg=self.colors['text_secondary'],
                                   padx=12, pady=4)
        self.login_badge.pack(side=tk.LEFT, padx=5)
        
        # Mode status badge
        self.mode_badge = tk.Label(right_header, text="Idle", 
                                  font=("Segoe UI", 9, "bold"),
                                  bg=self.colors['bg_card_light'], fg=self.colors['text_secondary'],
                                  padx=12, pady=4)
        self.mode_badge.pack(side=tk.LEFT, padx=5)
    
    def set_api_client(self, api_client):
        """Set API client reference and load shift time immediately"""
        self.api_client = api_client
        # ✅ Load immediately - no auth needed for public endpoint
        print("📡 API client set, loading shift time from public endpoint...")
        self.shift_time_badge.after(500, self.load_shift_time_from_api)
    
    def load_shift_time_from_api(self):
        """Load shift time from API in background thread"""
        if self.loading_attempted:
            print("⏳ Shift time already loading or loaded")
            return
        
        self.loading_attempted = True
        
        def fetch_shift_time():
            try:
                print("🔄 Loading shift time from API...")
                
                # Update UI to show loading state
                self.shift_time_badge.after(0, lambda: self.shift_time_badge.config(text="Shift: Loading..."))
                self.shift_updated_label.after(0, lambda: self.shift_updated_label.config(text="Fetching from server..."))
                
                # ✅ FIX: Check api_client trong thread
                if not self.api_client:
                    print("⚠️ No API client available in thread")
                    self._reset_to_default()
                    return
                
                if not hasattr(self.api_client, 'get_public_shift_time'):
                    print("⚠️ API client missing get_public_shift_time method")
                    self._reset_to_default()
                    return
                
                # Call API (public endpoint - no auth needed)
                shift_data = self.api_client.get_current_shift_time()
                
                if shift_data and shift_data.get('status') != 'error':
                    start_time = shift_data.get('startTime', '08:00')
                    end_time = shift_data.get('endTime', '17:00')
                    updated_at = shift_data.get('updatedAt', None)
                    status = shift_data.get('status', 'unknown')
                    
                    # Determine source based on status
                    if status == 'default':
                        source = "Default"
                    elif status == 'active':
                        source = "Server"
                    else:
                        source = "Server"
                    
                    # Update UI in main thread
                    self.shift_time_badge.after(0, lambda st=start_time, et=end_time, ua=updated_at, s=source: 
                                               self.update_shift_time_display(st, et, ua, s))
                    
                    print(f"✅ Loaded shift time: {start_time} - {end_time} (status: {status})")
                else:
                    print("⚠️ API returned error status, using default")
                    self._reset_to_default()
                
            except Exception as e:
                print(f"❌ Error loading shift time from API: {e}")
                import traceback
                traceback.print_exc()
                self._reset_to_default()
            
            finally:
                # Allow retry after 60 seconds
                self.shift_time_badge.after(60000, lambda: setattr(self, 'loading_attempted', False))
        
        # Run in background thread
        Thread(target=fetch_shift_time, daemon=True).start()
    
    def _reset_to_default(self):
        """Reset to default shift time"""
        def update_ui():
            self.update_shift_time_display("08:00", "17:00", None, "Default")
        
        self.shift_time_badge.after(0, update_ui)
    
    def update_shift_time_display(self, start_time, end_time, updated_at, source="Manual"):
        """Update shift time display in UI"""
        self.current_shift_start = start_time
        self.current_shift_end = end_time
        
        # Update shift time badge
        self.shift_time_badge.config(text=f"Shift: {start_time} - {end_time}")
        
        # Update last modified info
        if source == "Default":
            self.shift_updated_label.config(text="Default schedule")
        elif source == "Error":
            self.shift_updated_label.config(text="Using default, login to sync")
        elif source == "Server":
            if updated_at:
                try:
                    # Try to parse datetime and show just time
                    if "T" in updated_at:
                        time_part = updated_at.split('T')[1][:5]  # Get HH:MM
                        date_part = updated_at.split('T')[0]  # Get date
                        self.shift_updated_label.config(text=f"From server ({date_part})")
                    else:
                        self.shift_updated_label.config(text="From server")
                except:
                    self.shift_updated_label.config(text="From server")
            else:
                self.shift_updated_label.config(text="From server")
        else:
            # Manual update from admin
            from datetime import datetime
            current_time = datetime.now().strftime("%H:%M")
            self.shift_updated_label.config(text=f"Updated by {source} at {current_time}")
        
        print(f"🔄 Header updated: {start_time} - {end_time} (source: {source})")
    
    def update_login_status(self, admin_logged_in, employee_logged_in, api_client):
        """Update login badge"""
        if admin_logged_in:
            self.login_badge.config(text="Admin", 
                                   bg=self.colors['accent_red'], fg="white")
                
        elif employee_logged_in:
            name = getattr(api_client, 'full_name', 'Employee')
            # Truncate name if too long
            display_name = name if len(name) <= 12 else name[:9] + "..."
            self.login_badge.config(text=f"{display_name}", 
                                   bg=self.colors['accent_green'], fg="white")
        else:
            self.login_badge.config(text="Not logged in", 
                                   bg=self.colors['bg_card_light'], 
                                   fg=self.colors['text_secondary'])
    
    def update_shift_time(self, start_time, end_time, updated_by="Admin"):
        """Update shift time display - called after manual update"""
        self.update_shift_time_display(start_time, end_time, None, updated_by)
    
    def refresh_shift_time(self):
        """Refresh shift time from API - call after admin sets new shift time"""
        # ✅ DEBUG: Check api_client state
        print(f"🔄 Refreshing shift time...")
        print(f"   - API client exists: {self.api_client is not None}")
        print(f"   - Has method: {hasattr(self.api_client, 'get_public_shift_time') if self.api_client else False}")
        
        if not self.api_client:
            print("❌ Cannot refresh - API client is None!")
            print("   This usually means set_api_client() was not called yet")
            return
        
        if not hasattr(self.api_client, 'get_public_shift_time'):
            print("❌ Cannot refresh - API client missing get_public_shift_time method!")
            return
        
        print("✅ API client valid, proceeding with refresh...")
        self.loading_attempted = False  # Allow reload
        
        # Add small delay to ensure previous operation completed
        self.shift_time_badge.after(500, self.load_shift_time_from_api)
    
    def get_current_shift_time(self):
        """Get current shift time"""
        return {
            'start_time': self.current_shift_start,
            'end_time': self.current_shift_end
        }
    
    def reset_shift_time_to_default(self):
        """Reset shift time to default"""
        self.update_shift_time_display("08:00", "17:00", None, "Default")