//package org.example.faceattendancesystem.controller;
//
//import jakarta.validation.Valid;
//import jakarta.validation.constraints.*;
//import lombok.RequiredArgsConstructor;
//import org.example.faceattendancesystem.dto.PayrollAdjustmentRequest;
//import org.example.faceattendancesystem.dto.PayrollResponseDTO;
//import org.example.faceattendancesystem.entity.Users;
//import org.example.faceattendancesystem.service.PayrollService;
//import org.example.faceattendancesystem.service.impl.CustomUserDetailsImpl;
//import org.springframework.http.ResponseEntity;
//import org.springframework.security.access.prepost.PreAuthorize;
//import org.springframework.security.core.annotation.AuthenticationPrincipal;
//import org.springframework.web.bind.annotation.*;
//
//import java.time.LocalDate;
//import java.util.List;
//
//@RestController
//@RequestMapping("/api/payroll")
//@RequiredArgsConstructor
//@CrossOrigin(origins = "*") // Sửa sau khi deploy
//public class PayrollController {
//
//    private final PayrollService payrollService;
//
//    /**
//     * API TÍNH LƯƠNG CHI TIẾT CHO 1 NHÂN VIÊN
//     * Ví dụ: GET /api/payroll/calculate?employeeCode=EMP1764512846107&month=11&year=2025
//     */
//    @GetMapping("/calculate")
//    public ResponseEntity<PayrollResponseDTO> calculatePayroll(
//            @RequestParam(name = "employeeCode")
//            @NotBlank(message = "Mã nhân viên không được để trống")
//            @Pattern(regexp = "^EMP\\d+$", message = "Mã nhân viên phải có định dạng EMP + số")
//            String employeeCode,
//
//            @RequestParam(name = "month", required = false)
//            @Min(value = 1, message = "Tháng phải từ 1-12")
//            @Max(value = 12, message = "Tháng phải từ 1-12")
//            Integer month,
//
//            @RequestParam(name = "year", required = false)
//            @Min(value = 2000, message = "Năm không hợp lệ")
//            @Max(value = 2100, message = "Năm không hợp lệ")
//            Integer year) {
//
//        // Nếu không truyền → lấy tháng hiện tại
//        if (month == null) {
//            month = LocalDate.now().getMonthValue();
//        }
//        if (year == null) {
//            year = LocalDate.now().getYear();
//        }
//
//        PayrollResponseDTO result = payrollService.calculatePayroll(employeeCode, month, year);
//        return ResponseEntity.ok(result);
//    }
//    // 1. NHÂN VIÊN XEM LƯƠNG CỦA CHÍNH MÌNH
//    @GetMapping("/my-salary")
//    @PreAuthorize("hasAnyRole('EMPLOYEE', 'ADMIN')")
//    public ResponseEntity<PayrollResponseDTO> getMySalary(
//            @RequestParam(required = false) Integer month,
//            @RequestParam(required = false) Integer year,
//            @AuthenticationPrincipal CustomUserDetailsImpl currentUser) {  // fix type
//
//        if (month == null) month = LocalDate.now().getMonthValue();
//        if (year == null) year = LocalDate.now().getYear();
//
//        PayrollResponseDTO result = payrollService.calculatePayroll(
//                currentUser.getUser().getEmployeeCode(), month, year);  // lấy Users từ CustomUserDetailsImpl
//
//        return ResponseEntity.ok(result);
//    }
//
//
//    // 2. ADMIN XEM LƯƠNG CỦA 1 NHÂN VIÊN BẤT KỲ
//    @GetMapping("/{employeeCode}")
//    @PreAuthorize("hasRole('ADMIN')")
//    public ResponseEntity<PayrollResponseDTO> getEmployeeSalary(
//            @PathVariable String employeeCode,
//            @RequestParam(required = false) Integer month,
//            @RequestParam(required = false) Integer year) {
//
//        if (month == null) month = LocalDate.now().getMonthValue();
//        if (year == null) year = LocalDate.now().getYear();
//
//        PayrollResponseDTO result = payrollService.calculatePayroll(employeeCode, month, year);
//        return ResponseEntity.ok(result);
//    }
//
//    // 3. ADMIN XEM BẢNG LƯƠNG TOÀN CÔNG TY (CÓ PHÂN TRANG + TÌM KIẾM)
//    // CHỈ SỬA 1 DÒNG DUY NHẤT:
//    @GetMapping("/all")  // ← ĐỔI TỪ @GetMapping THÀNH @GetMapping("/all")
//    @PreAuthorize("hasRole('ADMIN')")
//    public ResponseEntity<List<PayrollResponseDTO>> getAllPayroll(
//            @RequestParam(required = false) Integer month,
//            @RequestParam(required = false) Integer year,
//            @RequestParam(defaultValue = "0") int page,
//            @RequestParam(defaultValue = "50") int size) {
//
//        if (month == null) month = LocalDate.now().getMonthValue();
//        if (year == null) year = LocalDate.now().getYear();
//
//        List<PayrollResponseDTO> payrollList = payrollService.calculatePayrollForAll(month, year, page, size);
//        return ResponseEntity.ok(payrollList);
//    }
//    /**
//     * API KIỂM TRA SỨC KHỎE – DÙNG ĐỂ TEST KẾT NỐI
//     */
//    @GetMapping("/health")
//    public ResponseEntity<String> health() {
//        return ResponseEntity.ok("Payroll Service đang chạy ngon lành – Sếp " + LocalDate.now());
//    }
//
//    @PostMapping("/adjust")
//    @PreAuthorize("hasRole('ADMIN')")
//    public ResponseEntity<PayrollResponseDTO> adjustPayroll(@Valid @RequestBody PayrollAdjustmentRequest request) {
//        PayrollResponseDTO result = payrollService.adjustPayroll(request);
//        return ResponseEntity.ok(result);
//    }
//}