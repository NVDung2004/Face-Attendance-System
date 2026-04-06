# Face Attendance System

## Cách cài thư viện

Mở PowerShell ở thư mục gốc của project rồi chạy:

```powershell
cd E:\prj\Face-Attendance-System-2
E:\prj\Face-Attendance-System-2\.venv\Scripts\python.exe -m pip install -r .\requirements.txt
```

Nếu bạn chưa có `.venv` thì tạo bằng Python 3.10:

```powershell
cd E:\prj\Face-Attendance-System-2
py -3.10 -m venv .venv
```

## Cách chạy backend

```powershell
cd E:\prj\Face-Attendance-System-2
.\mvnw.cmd clean spring-boot:run
```

## Cách chạy frontend

```powershell
cd E:\prj\Face-Attendance-System-2\face-attendance-client\src
E:\prj\Face-Attendance-System-2\.venv\Scripts\python.exe new_main.py
```

## Lưu ý

- MySQL phải đang chạy.
- Database phải có tên `FaceAttendanceSystem`.
- Java nên là JDK 23.
- Python nên là 3.10.
- Nếu lỗi cài thư viện, chạy lại bằng đúng file `python.exe` trong `.venv`.