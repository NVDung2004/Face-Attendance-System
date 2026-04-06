//package org.example.faceattendancesystem.dto;
//
//import lombok.AllArgsConstructor;
//import lombok.Getter;
//import lombok.NoArgsConstructor;
//import lombok.Setter;
//
//import java.math.BigDecimal;
//
//@Getter
//@Setter
//@AllArgsConstructor
//@NoArgsConstructor
//public class PayrollResponseDTO {
//    private String employeeCode;
//    private String fullName;
//    private String levelName;
//    private BigDecimal baseSalary;           // Lương khung (tham khảo)
//    private BigDecimal negotiatedSalary;     // Lương thật (monthly_salary)
//
//    private int workingDays;                 // Số ngày làm việc thực tế
//    private int totalOtHours;                // Tổng giờ OT
//    private BigDecimal otAmount;             // Tiền OT = giờ × hourly_rate × hệ số
//    private BigDecimal leaveDeduction;       // Trừ tiền nghỉ không lương
//    private BigDecimal grossSalary;          // Tổng trước thuế
//    private BigDecimal insurance;            // BHXH, BHYT, BHTN (10.5% nhân viên + 21.5% công ty)
//    private BigDecimal taxableIncome;        // Thu nhập chịu thuế
//    private BigDecimal personalIncomeTax;    // Thuế TNCN
//    private BigDecimal netSalary;            // Lương ròng về tay
//    private BigDecimal hourlyRate; // Lương giờ
//
//    private String monthYear;                // "11/2025"
//    private BigDecimal adjustmentAmount;   // Số tiền điều chỉnh (+/-)
//    private String adjustmentReason;       // Lý do: "Thưởng KPI", "Phạt đi muộn", "Hoàn tiền xăng xe"
//
//}
