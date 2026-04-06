package org.example.faceattendancesystem.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import java.time.LocalDate;
import java.time.LocalDateTime;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class AttendanceResponseDTO {
    private Long attendanceLogId;
    private String employeeCode;
    private String fullName;

    private LocalDateTime checkInTime;      // Thời gian Check-in
    private LocalDateTime checkOutTime;     // Thời gian Check-out
    private String message;                 // Thông báo: "Check-in thành công"
    private String attendanceStatus;        // Trạng thái: ON_TIME, LATE, EARLY_LEAVE, FULL_TIME


    private Integer otMinutes;              // Số phút OT
    private LocalDate workDate;             // Ngày làm việc
    private Double totalWorkingHours;       // Tổng giờ làm việc

    private LocalDateTime createdAt;        // Thời gian tạo record
    private LocalDateTime updatedAt;        // Thời gian cập nhật


    private Double similarity;              // Độ tương đồng khuôn mặt (%)
    private String statusDescription;       // Mô tả chi tiết status


    private String department;
    private String position;
}

