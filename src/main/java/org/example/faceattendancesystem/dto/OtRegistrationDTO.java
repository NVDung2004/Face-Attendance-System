package org.example.faceattendancesystem.dto;

import lombok.Data;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.DecimalMin;

@Data
public class OtRegistrationDTO {
    // Không cần gửi EmployeeCode từ client, Backend sẽ lấy từ token

    @NotBlank(message = "Date is required in YYYY-MM-DD format")
    private String date;

    @NotNull(message = "Hours is required")
    @DecimalMin(value = "0.5", message = "Minimum hours is 0.5")
    private Double hours;

    @NotBlank(message = "Reason is required")
    private String reason;
}