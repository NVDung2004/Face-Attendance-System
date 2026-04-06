package org.example.faceattendancesystem.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@AllArgsConstructor
@NoArgsConstructor
public class JobLevelResponseDTO {
    private Long levelId;
    private String levelName;
    private java.math.BigDecimal baseSalary;
    private java.math.BigDecimal hourlyRate;
}
