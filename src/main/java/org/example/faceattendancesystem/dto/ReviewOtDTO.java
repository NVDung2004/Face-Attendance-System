package org.example.faceattendancesystem.dto;

import lombok.Data;

@Data
public class ReviewOtDTO {
    private String status;  // "APPROVED" or "REJECTED"
    private String note;    // Ghi chú (optional)
}