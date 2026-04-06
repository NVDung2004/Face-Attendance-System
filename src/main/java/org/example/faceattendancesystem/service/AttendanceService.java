package org.example.faceattendancesystem.service;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

import org.example.faceattendancesystem.dto.AttendanceRequestDTO;
import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.dto.ManualOverrideDTO;
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

public interface AttendanceService {
    /**
     * Thống kê tổng số nhân viên đi làm ĐÚNG GIỜ và TRỄ theo ngày
     */
    Map<String, Integer> getAttendanceSummaryByDay(java.time.LocalDate date);
    /**
     * Thống kê tổng số nhân viên đi làm ĐÚNG GIỜ và TRỄ theo tháng
     */
    Map<String, Integer> getAttendanceSummaryByMonth(int year, int month);

    // --- CORE ATTENDANCE LOGIC ---

    /**
     * Phương thức chính xử lý cả Check-in và Check-out (sử dụng FaceService nội bộ).
     */
    AttendanceResponseDTO processAttendance(AttendanceRequestDTO request);

    // --- ADMIN / REPORTING METHODS ---

    /**
     * Lấy danh sách toàn bộ các bản ghi chấm công (dành cho Admin) - WITH PAGINATION.
     */
    Page<AttendanceResponseDTO> getAllAttendanceLogs(Pageable pageable);
    
    /**
     * Lấy danh sách toàn bộ các bản ghi chấm công (dành cho Admin) - NO PAGINATION (Legacy).
     * @deprecated Use {@link #getAllAttendanceLogs(Pageable)} instead
     */
    @Deprecated
    List<AttendanceResponseDTO> getAllAttendanceLogs();
    
    /**
     * Lấy lịch sử chấm công của một nhân viên.
     */
    List<AttendanceResponseDTO> getAttendanceLogsByEmployeeCode(String employeeCode);
    /**
     * Admin sửa thủ công Log chấm công.
     */
    AttendanceResponseDTO manualOverrideAttendance(ManualOverrideDTO dto);

    /**
     * Lấy tóm tắt Log chấm công hôm nay (dành cho màn hình public).
     */
    List<AttendanceResponseDTO> getTodaySummary();

    /**
     * Admin xóa Log chấm công theo nhân viên và ngày.
     */
    void deleteAttendanceLogByUserAndDate(String employeeCode, LocalDate date);
    List<AttendanceResponseDTO> getAttendanceLogsByDate(LocalDate date);

    /**
     * Lấy danh sách log chấm công trong khoảng ngày (dùng cho chi tiết theo tháng)
     */
    List<AttendanceResponseDTO> getAttendanceLogsByDateRange(LocalDate start, LocalDate end);
}
