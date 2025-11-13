package org.example.faceattendancesystem.dto;

import lombok.Getter;
import lombok.Setter;
import java.time.LocalDateTime;

@Getter
@Setter
public class AttendanceResponseDTO {

    private String employeeCode;

    private String fullName;

    private LocalDateTime checkInTime; // Thời gian Check-in của ngày

    private LocalDateTime checkOutTime; // Thời gian Check-out của ngày

    private String message; // Thông báo trạng thái: "Check-in thành công", "Check-out thành công"

    private String attendanceStatus; // Trạng thái: "ON_TIME", "LATE", "EARLY_LEAVE"

    private Double totalWorkingHours; // Tổng giờ làm việc (nếu đã Check-out)

}