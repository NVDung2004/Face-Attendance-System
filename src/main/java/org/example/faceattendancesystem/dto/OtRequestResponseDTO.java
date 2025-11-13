package org.example.faceattendancesystem.dto;

import lombok.Getter;
import lombok.Setter;
import java.time.LocalDateTime;

@Getter
@Setter
public class OtRequestResponseDTO {

    private Long otRequestId;

    private LocalDateTime requestDate;

    private Float requestHours;

    private String status; // PENDING, APPROVED, REJECTED

    // Thông tin người yêu cầu
    private String requesterEmployeeCode;
    private String requesterFullName;
    private String reason;
    // Thông tin người phê duyệt
    private String approverFullName;
    private LocalDateTime approvedAt; // Thời gian phê duyệt
}