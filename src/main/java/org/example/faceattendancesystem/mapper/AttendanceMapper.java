package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.entity.AttendanceLog;
import java.time.temporal.ChronoUnit;

public class AttendanceMapper {

    public static AttendanceResponseDTO toResponseDTO(AttendanceLog log) {
        AttendanceResponseDTO dto = new AttendanceResponseDTO();
        dto.setAttendanceLogId(log.getAttendance_log_id());      // User info
        dto.setEmployeeCode(log.getUser().getEmployeeCode());
        dto.setFullName(log.getUser().getFullName());

        //  FIX: LẤY DEPARTMENT VÀ POSITION TỪ DATABASE
        if (log.getUser().getPosition() != null) {
            dto.setPosition(log.getUser().getPosition().getName());

            if (log.getUser().getPosition().getDepartment() != null) {
                dto.setDepartment(log.getUser().getPosition().getDepartment().getName());
            } else {
                dto.setDepartment("No Department");
            }
        } else {
            dto.setPosition("No Position");
            dto.setDepartment("No Department");
        }

        // Attendance data
        dto.setCheckInTime(log.getCheckInTime());
        dto.setCheckOutTime(log.getCheckOutTime());
        dto.setAttendanceStatus(log.getAttendanceStatus().toString());
        dto.setOtMinutes(log.getOtMinutes() != null ? log.getOtMinutes() : 0);
        dto.setWorkDate(log.getWorkDate());

        // Calculate total working hours
        if (log.getCheckInTime() != null && log.getCheckOutTime() != null) {
            long totalMinutes = ChronoUnit.MINUTES.between(
                    log.getCheckInTime(),
                    log.getCheckOutTime()
            );
            dto.setTotalWorkingHours(totalMinutes / 60.0);
        } else {
            dto.setTotalWorkingHours(0.0);
        }

        dto.setCreatedAt(log.getCreatedAt());
        dto.setUpdatedAt(log.getUpdatedAt());

        return dto;
    }
}