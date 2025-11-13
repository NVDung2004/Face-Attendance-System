package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.entity.AttendanceLog;

public class AttendanceMapper {

    /**
     * Chuyển đổi Entity AttendanceLog thành DTO Response.
     */
    public static AttendanceResponseDTO toResponseDTO(AttendanceLog log) {
        AttendanceResponseDTO dto = new AttendanceResponseDTO();

        // Thông tin User (lấy qua mối quan hệ)
        dto.setEmployeeCode(log.getUser().getEmployeeCode());
        dto.setFullName(log.getUser().getFullName());
        dto.setEmployeeCode(log.getAttendanceStatus());
        // Thông tin Chấm công
        dto.setCheckInTime(log.getCheckInTime());
        dto.setCheckOutTime(log.getCheckOutTime());
        dto.setAttendanceStatus(log.getAttendanceStatus());

        // Tính tổng giờ làm (Giả định logic tính toán sẽ nằm trong Service)
        // dto.setTotalWorkingHours(...);

        dto.setMessage(log.getAttendanceStatus()); // Message có thể là Status ban đầu

        return dto;
    }
}