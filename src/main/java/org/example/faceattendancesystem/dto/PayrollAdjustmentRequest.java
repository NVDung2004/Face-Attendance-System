//package org.example.faceattendancesystem.dto;
//
//import jakarta.validation.constraints.*;
//import lombok.Data;
//import lombok.Getter;
//import lombok.Setter;
//
//import java.math.BigDecimal;
//
//@Getter
//@Setter
//@Data
//public class PayrollAdjustmentRequest {
//
//    @NotBlank(message = "Mã nhân viên không được để trống")
//    @Pattern(regexp = "^EMP\\d+$", message = "Mã nhân viên phải có định dạng EMP + số")
//    private String employeeCode;
//
//    @Min(1) @Max(12)
//    private int month;
//
//    @Min(2000) @Max(2100)
//    private int year;
//
//    @NotNull(message = "Số tiền điều chỉnh không được để trống")
//    private BigDecimal adjustmentAmount; // THAY Long → BigDecimal (có thể âm)
//
//    @NotBlank(message = "Lý do điều chỉnh không được để trống")
//    private String reason;
//}
