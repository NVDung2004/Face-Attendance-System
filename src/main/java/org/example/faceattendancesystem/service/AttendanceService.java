package org.example.faceattendancesystem.service;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Optional;

import org.example.faceattendancesystem.dto.AttendanceRequestDTO;
import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.Users;

public interface AttendanceService {


    //* Phương thức chính xử lý cả Check-in và Check-out.
    AttendanceResponseDTO processAttendance(AttendanceRequestDTO request);

    //Phương thức Admin dùng để đăng ký hoặc cập nhật Face Vector cho User.
    void registerFaceVector(String employeeCode, String faceVectorBase64);

    //Lấy danh sách toàn bộ các bản ghi chấm công (dành cho Admin).
    List<AttendanceLog> getAllAttendanceLogs();

    //Lấy lịch sử chấm công của một nhân viên.
    List<AttendanceLog> getAttendanceLogsByEmployeeCode(String employeeCode);
    boolean setGlobalShiftTime(String startTime, String endTime);
    Map<String, String> getCurrentShiftTime();
    void markAsLeave(String employeeCode, LocalDate leaveDate);
}
