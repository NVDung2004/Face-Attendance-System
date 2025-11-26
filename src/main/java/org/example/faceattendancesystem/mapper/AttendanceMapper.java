package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.entity.AttendanceLog;
import java.time.temporal.ChronoUnit;

public class AttendanceMapper {

    /**
     * Chuyển đổi Entity AttendanceLog thành DTO Response
     */
    public static AttendanceResponseDTO toResponseDTO(AttendanceLog log) {
        AttendanceResponseDTO dto = new AttendanceResponseDTO();

        // ✅ Thông tin User
        dto.setEmployeeCode(log.getUser().getEmployeeCode());
        dto.setFullName(log.getUser().getFullName());
        if (log.getUser().getPosition() != null) {
            // Lấy Position name từ Positions entity
            dto.setPosition(log.getUser().getPosition().getName());

            // Lấy Department name từ Department entity thông qua Positions
            if (log.getUser().getPosition().getDepartment() != null) {
                dto.setDepartment(log.getUser().getPosition().getDepartment().getName()); // Assuming Department has getName()
            } else {
                dto.setDepartment("No Department");
            }
        } else {
            dto.setPosition("No Position");
            dto.setDepartment("No Department");
        }
        // ✅ Thông tin Chấm công
        dto.setCheckInTime(log.getCheckInTime());
        dto.setCheckOutTime(log.getCheckOutTime());
        dto.setAttendanceStatus(log.getAttendanceStatus() != null ? log.getAttendanceStatus().toString() : "N/A");

        // ✅ Thêm OT minutes
        dto.setOtMinutes(log.getOtMinutes() != null ? log.getOtMinutes() : 0);

        // ✅ Thêm work date
        dto.setWorkDate(log.getWorkDate());

        // ✅ Tính tổng giờ làm
        if (log.getCheckInTime() != null && log.getCheckOutTime() != null) {
            long totalMinutes = ChronoUnit.MINUTES.between(
                    log.getCheckInTime(),
                    log.getCheckOutTime()
            );
            double totalHours = totalMinutes / 60.0;
            dto.setTotalWorkingHours(totalHours);
        } else {
            dto.setTotalWorkingHours(0.0);
        }

        // ✅ Thêm created/updated time
        dto.setCreatedAt(log.getCreatedAt());
        dto.setUpdatedAt(log.getUpdatedAt());

        return dto;
    }
}