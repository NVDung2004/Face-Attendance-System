# Face Attendance System - Phan Tich Techstack, So Lieu, Diem Dac Biet

## 1. Tong quan du an

Face Attendance System la he thong cham cong bang nhan dien khuon mat theo mo hinh client-server.

- Client desktop (Python) xu ly camera, AI, liveness va giao dien.
- Backend API (Java Spring Boot) xu ly auth, business logic va audit.
- Database MySQL luu users, face vectors, attendance logs, shift va overtime.

## 2. Tech stack

### Backend

- Java 23
- Spring Boot 3.5.6
- Spring Security
- Spring Data JPA (Hibernate)
- JWT (`jjwt` 0.11.5)
- MySQL Connector
- Lombok

### Frontend/Desktop

- Python
- customtkinter
- opencv-python
- mediapipe
- face-recognition
- ultralytics (YOLOv8)
- tensorflow + keras
- requests
- pyttsx3, gTTS, pygame

### Database/Infra

- MySQL
- HikariCP connection pooling
- Migration scripts (structure theo huong Flyway)

## 3. So lieu ky thuat da co trong code

### Liveness va anti-spoof thresholds

- `FAKE_THRESHOLD_SCORE = 24` (mat binh thuong)
- `FAKE_THRESHOLD_WITH_GLASSES = 30` (khi deo kinh)
- `TEMPORAL_WINDOW_SIZE = 30` frames
- `TEMPORAL_MIN_FRAMES = 10`
- `CONSENSUS_LCD_THRESHOLD = 1` (phat hien LCD 1 lan la block)
- `CONSENSUS_PAUSED_THRESHOLD = 2`
- `CONSENSUS_FAKE_RATIO_THRESHOLD = 0.55`
- `CONSENSUS_REAL_CONF_THRESHOLD = 0.92`
- `HARD_FAKE_BLOCK_DURATION = 15s`

### Runtime camera

- Camera target: `1280x720 @ 30fps`
- Lockout ngan trong camera flow: `4s` khi nghi replay/screen fake

### AI decision guardrails

- Nhan label real can confidence > `0.90`
- Can khoang cach top1-top2 > `0.15` de giam false accept

## 4. Diem dac biet (khac he thong cham cong thong thuong)

### 4.1 Anti-spoofing da lop

- Ket hop AI classification va signal-based checks.
- Phat hien replay/screen fake theo pattern: LCD, flicker, moire.
- Temporal consensus theo nhieu frame, khong quyet dinh bang 1 frame.
- Co hard block 15 giay va scene-change reset de nguoi that tiep theo van check-in duoc.

### 4.2 Ho tro deo khau trang

- Luu va su dung ca `full_face_vector` va `upper_face_vector`.
- Match strategy thay doi theo trang thai mask.

### 4.3 Kien truc hybrid

- Client cache embedding de giam do tre.
- Server verify ket qua de dam bao an toan va auditability.

## 5. Co gi moi trong project nay

- Khong dung anti-spoof 1 model duy nhat, ma dung nhieu lop + temporal consensus.
- Co scene-change reset block (thuc dung cho luong nguoi check-in lien tuc).
- Co bo rule pattern replay co cau truc (`Moire+Border`, `Reflection+Moire`, combo replay).
- Co mask-aware recognition thay vi bo qua case deo khau trang.

## 6. Project mang lai duoc gi

### Business

- Giam gian lan cham cong bang anh/video replay.
- Minh bach du lieu di muon/ve som/OT.
- Giam thao tac thu cong trong quy trinh HR.

### Ky thuat

- Chung minh nang luc full-stack (desktop AI + backend enterprise).
- Trien khai security flow day du (JWT, RBAC, audit logs).
- Co tu duy toi uu real-time processing (cache, frame window, thresholds).

## 7. CV body de dung ngay

### Mau ngan (2-3 dong)

Built a full-stack Face Attendance System using Python (OpenCV, MediaPipe, YOLOv8, CustomTkinter) and Java Spring Boot (Security, JPA, JWT, MySQL). Implemented real-time check-in/out with multi-layer anti-spoofing (LCD/flicker/moire + temporal consensus of 30 frames), role-based access control, and attendance/OT workflows. Added mask-aware recognition and hybrid client-cache/server-verify architecture for speed and reliability.

### Mau tieng Viet

Xay dung he thong cham cong nhan dien khuon mat theo mo hinh client-server voi Python desktop app va Java Spring Boot backend. Trien khai anti-spoofing da lop (LCD/flicker/moire + temporal consensus), lockout va scene-change reset, cung voi co che nhan dien khi deo khau trang. He thong ho tro check-in/check-out thoi gian thuc, quan ly ca lam, OT, audit log, va phan quyen ADMIN/EMPLOYEE.

## 8. Luu y khi viet CV (quan trong)

- Cac so lieu tren la **engineering thresholds trong he thong** (co trong code).
- Neu can so lieu kieu benchmark (FAR/FRR, TPR/FPR, latency p95), can bo test dataset va report measurement rieng.
- Co the viet CV theo huong: "Implemented anti-spoofing thresholds and temporal consensus in production flow" de trung thuc va manh ky thuat.
