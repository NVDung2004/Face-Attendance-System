package org.example.faceattendancesystem.dto;

import lombok.Data;

@Data
public class OtRequestDTO {
    private Long id;

    // Thông tin người gửi
    private String employeeCode;
    private String fullName;

    // Thông tin yêu cầu
    private String requestDate;
    private Double hoursRequested;
    private String reason;

    // Trạng thái duyệt
    private String status;
    private String createdAt;

    // Thông tin duyệt (Chỉ Admin mới có)
    private String approverName;
    private String reviewNote;
    private String reviewedAt;
}