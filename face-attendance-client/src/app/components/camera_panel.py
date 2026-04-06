import customtkinter as ctk
from PIL import Image
import cv2

class CameraPanelComponent:
    def __init__(self, parent, colors):
        self.colors = colors
        self.setup_panel(parent)
    
    def setup_panel(self, parent):
        self.container = ctk.CTkFrame(parent, fg_color=self.colors.get('bg_card', '#1c1c1c'))
        self.container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Header
        header = ctk.CTkFrame(self.container, fg_color="transparent", height=50)
        header.pack(fill="x", padx=16, pady=(10, 5))
        
        ctk.CTkLabel(header, text="Live Feed", font=("Segoe UI", 16, "bold"), 
                     text_color="white").pack(side="left")
        
        stats = ctk.CTkFrame(header, fg_color="transparent")
        stats.pack(side="right")
        
        # 1. Badge Kết Quả (Check-in Success/Fail)
        self.result_frame = ctk.CTkFrame(stats, fg_color="transparent") 
        
        self.result_badge = ctk.CTkLabel(self.result_frame, text="", font=("Segoe UI", 13, "bold"),
                                         text_color="white", fg_color="transparent", 
                                         corner_radius=6, height=28, padx=12)
        self.result_badge.pack(side="left", padx=(0, 5))
        
        self.result_name = ctk.CTkLabel(self.result_frame, text="", font=("Segoe UI", 13),
                                        text_color="white")
        self.result_name.pack(side="left")

        # 2. FPS - REMOVED as per request
        # self.fps_label = ctk.CTkLabel(stats, text="-- FPS", font=("Segoe UI", 12), text_color="gray")
        # self.fps_label.pack(side="left", padx=10)
        
        # 3. Trạng thái (Verify 1/4...)
        self.status_label = ctk.CTkLabel(stats, text="Ready", font=("Segoe UI", 13, "bold"), text_color="gray")
        self.status_label.pack(side="left", padx=10)
        
        # 4. Thanh Tiến Trình (To hơn)
        self.progress = ctk.CTkProgressBar(stats, width=200, height=16, corner_radius=8)
        self.progress.set(0)
        self.progress.pack(side="left", padx=5)
        
        # Camera Area
        cam_frame = ctk.CTkFrame(self.container, fg_color="black")
        cam_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.canvas = ctk.CTkLabel(cam_frame, text="", fg_color="transparent")
        self.canvas.pack(fill="both", expand=True)
        
        self.placeholder = ctk.CTkLabel(self.canvas, text="Camera Stopped", font=("Segoe UI", 20), text_color="gray")
        self.placeholder.place(relx=0.5, rely=0.5, anchor="center")

    def display_frame(self, frame):
        if frame is None: return
        try:
            if self.placeholder.winfo_ismapped(): self.placeholder.place_forget()
            
            # Convert & Resize
            img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, _ = img.shape
            c_w = self.canvas.winfo_width()
            c_h = self.canvas.winfo_height()
            
            if c_w > 10 and c_h > 10:
                scale = min(c_w/w, c_h/h)
                nw, nh = int(w*scale), int(h*scale)
                img = cv2.resize(img, (nw, nh))
            
            pil_img = Image.fromarray(img)
            ctk_img = ctk.CTkImage(light_image=pil_img, size=(pil_img.width, pil_img.height))
            self.canvas.configure(image=ctk_img)
            self.canvas.image = ctk_img
        except: pass

    def update_stats(self, fps=0, step=0, max_steps=4, verified=False, sus=0, result=None, user_name="", temporal_progress=0.0, temporal_frames=0):
        # self.fps_label.configure(text=f"{int(fps)} FPS") # REMOVED as per request
        
        val = 0.0
        if verified:
            val = 1.0
            col = self.colors.get('accent_green', '#00ff00')
            self.status_label.configure(text="VERIFIED ", text_color=col)
        else:
            if temporal_progress > 0:
                val = min(temporal_progress, 0.95)
                col = self.colors.get('accent_cyan', '#00ccff')
                txt = f"Analyzing {int(temporal_progress * 100)}%"
                if sus > 0: txt += f" (Sus:{sus})"
                self.status_label.configure(text=txt, text_color="cyan")
            elif step > 0:
                if max_steps > 0: val = min(step / max_steps, 0.95)
                col = self.colors.get('accent_blue', '#0099ff')
                txt = f"Verifying {step}/{max_steps}"
                if sus > 0: txt += f" (Sus:{sus})"
                self.status_label.configure(text=txt, text_color="orange")
            else:
                val = 0.0
                col = self.colors.get('accent_orange', '#ff9900')
                self.status_label.configure(text="Detecting Face...", text_color="orange")
                
        self.progress.set(val)
        self.progress.configure(progress_color=col)
        
        if result == "success":
            self.result_badge.configure(text="✔ SUCCESS", fg_color="green")
            self.result_name.configure(text=user_name)
            self.result_frame.pack(side="left", padx=10)
        elif result == "failed":
            self.result_badge.configure(text=" FAILED", fg_color="red")
            self.result_name.configure(text="") 
            self.result_frame.pack(side="left", padx=10)
        elif result == "reset":
            self.result_frame.pack_forget()

    def reset_display(self):
        """Xóa màn hình camera thành màu đen ngay lập tức"""
        
        # 1. Lấy kích thước hiện tại
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        
        # Fallback nếu chưa render xong
        if w < 10: w = 640
        if h < 10: h = 480
            
        # 2. Tạo một ảnh MÀU ĐEN (Black Image)
        black_img = Image.new('RGB', (w, h), (0, 0, 0))
        ctk_img = ctk.CTkImage(light_image=black_img, size=(w, h))
        
        # 3. Gán ảnh đen vào canvas để đè lên frame cũ
        self.canvas.configure(image=ctk_img)
        self.canvas.image = ctk_img 
        
        # 4. Hiển thị chữ "Camera Stopped"
        self.placeholder.place(relx=0.5, rely=0.5, anchor="center")
        
        # 5. Reset các chỉ số
        self.progress.set(0)
        self.status_label.configure(text="Ready", text_color="gray")
        self.result_frame.pack_forget()