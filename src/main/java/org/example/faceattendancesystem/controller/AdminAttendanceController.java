package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
import org.example.faceattendancesystem.dto.*; // Đã bao gồm OtRequestDTO
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.repository.AttendanceLogRepository;
import org.example.faceattendancesystem.repository.AttendanceOverrideRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.AttendanceService;
import org.example.faceattendancesystem.service.FaceService;
import org.example.faceattendancesystem.service.OvertimeService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/admin") // Base path cho tất cả các API Admin
@PreAuthorize("hasRole('ADMIN')")
public class AdminAttendanceController {
    /**
     * API: Thống kê tổng số nhân viên đi làm đúng giờ và trễ theo ngày
     * GET /api/admin/summary/day?date=2025-12-20
     */
    @GetMapping("/summary/day")
    public ResponseEntity<Map<String, Integer>> getAttendanceSummaryByDay(@RequestParam("date") String dateStr) {
        try {
            LocalDate date = LocalDate.parse(dateStr);
            Map<String, Integer> summary = attendanceService.getAttendanceSummaryByDay(date);
            return ResponseEntity.ok(summary);
        } catch (Exception e) {
            logger.error("Lỗi thống kê theo ngày: {}", e.getMessage());
            return ResponseEntity.status(400).body(Map.of());
        }
    }

    /**
     * API: Thống kê tổng số nhân viên đi làm đúng giờ và trễ theo tháng
     * GET /api/admin/summary/month?year=2025&month=12
     */
    @GetMapping("/summary/month")
    public ResponseEntity<Map<String, Integer>> getAttendanceSummaryByMonth(@RequestParam("year") int year,
                                                                           @RequestParam("month") int month) {
        try {
            Map<String, Integer> summary = attendanceService.getAttendanceSummaryByMonth(year, month);
            return ResponseEntity.ok(summary);
        } catch (Exception e) {
            logger.error("Lỗi thống kê theo tháng: {}", e.getMessage());
            return ResponseEntity.status(400).body(Map.of());
        }
    }

    private final Logger logger = LoggerFactory.getLogger(AdminAttendanceController.class);

        /**
         * API: Lấy chi tiết chấm công từng nhân viên theo ngày (cho UI card view)
         * GET /api/admin/summary/day/detail?date=2025-12-20
         */
        @GetMapping("/summary/day/detail")
        public ResponseEntity<List<AttendanceResponseDTO>> getAttendanceDetailByDay(@RequestParam("date") String dateStr) {
            try {
                LocalDate date = LocalDate.parse(dateStr);
                List<AttendanceResponseDTO> details = attendanceService.getAttendanceLogsByDate(date);
                return ResponseEntity.ok(details);
            } catch (Exception e) {
                logger.error("Lỗi lấy chi tiết chấm công theo ngày: {}", e.getMessage());
                return ResponseEntity.status(400).body(List.of());
            }
        }

        /**
         * API: Lấy chi tiết chấm công từng nhân viên theo tháng (cho UI card view)
         * GET /api/admin/summary/month/detail?year=2025&month=12
         */
        @GetMapping("/summary/month/detail")
        public ResponseEntity<List<AttendanceResponseDTO>> getAttendanceDetailByMonth(@RequestParam("year") int year,
                                                                                     @RequestParam("month") int month) {
            try {
                // Lấy tất cả log trong tháng
                LocalDate start = LocalDate.of(year, month, 1);
                LocalDate end = start.withDayOfMonth(start.lengthOfMonth());
                List<AttendanceResponseDTO> details = attendanceService.getAttendanceLogsByDateRange(start, end);
                return ResponseEntity.ok(details);
            } catch (Exception e) {
                logger.error("Lỗi lấy chi tiết chấm công theo tháng: {}", e.getMessage());
                return ResponseEntity.status(400).body(List.of());
            }
        }

    @Autowired
    private AttendanceService attendanceService;
    @Autowired
    private FaceService faceService;
    @Autowired
    private OvertimeService overtimeService;
    @Autowired
    private UsersRepository usersRepository;
    @Autowired
    private AttendanceLogRepository attendanceLogRepository;
    @Autowired
    private AttendanceOverrideRepository attendanceOverrideRepository;

    // 1. API: Đăng ký Face Vector
    @PostMapping("/register-face")
    public ResponseEntity<Map<String, Object>> registerFace(@Valid @RequestBody FaceRegisterRequestDTO request) {
        try {
            faceService.registerFaceVectorWithMask(
                    request.getEmployeeCode(),
                    request.getFaceVectorBase64(),
                    request.getUpperFaceVector()
            );

            // Logic phản hồi
            boolean hasMaskSupport = request.getUpperFaceVector() != null && !request.getUpperFaceVector().isEmpty();
            logger.info(" Face registered for: {} (mask support: {})", request.getEmployeeCode(), hasMaskSupport);

            return ResponseEntity.ok(Map.of("success", true, "hasMaskSupport", hasMaskSupport));

        } catch (BusinessException e) {
            logger.error("Face registration failed: {}", e.getMessage());
            throw e;
        }
    }

    // 2. API: Sửa tay chấm công
    @PostMapping("/override")
    public ResponseEntity<AttendanceResponseDTO> manualOverride(@Valid @RequestBody ManualOverrideDTO dto) {
        AttendanceResponseDTO result = attendanceService.manualOverrideAttendance(dto);
        logger.warn("ADMIN ĐÃ SỬA TAY CHẤM CÔNG: {} | {} | {} | Lý do: {}",
                dto.employeeCode(), dto.date(), dto.status(), dto.reason());
        return ResponseEntity.ok(result);
    }


    // 3. API: Lấy tất cả Logs ( WITH PAGINATION)
    @GetMapping("/logs")
    public ResponseEntity<org.springframework.data.domain.Page<AttendanceResponseDTO>> getAllAttendanceLogs(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size,
            @RequestParam(defaultValue = "workDate,desc") String sort) {
        
        // Parse sort parameter (e.g., "workDate,desc" or "checkInTime,asc")
        String[] sortParams = sort.split(",");
        String sortField = sortParams[0];
        org.springframework.data.domain.Sort.Direction direction = sortParams.length > 1 && sortParams[1].equalsIgnoreCase("asc") 
            ? org.springframework.data.domain.Sort.Direction.ASC 
            : org.springframework.data.domain.Sort.Direction.DESC;
        
        org.springframework.data.domain.Pageable pageable = org.springframework.data.domain.PageRequest.of(
            page, size, org.springframework.data.domain.Sort.by(direction, sortField)
        );
        
        return ResponseEntity.ok(attendanceService.getAllAttendanceLogs(pageable));
    }

    // 4. API: Lấy Logs theo nhân viên
    @GetMapping("/logs/{employeeCode}")
    public ResponseEntity<List<AttendanceResponseDTO>> getAttendanceLogsByEmployee(@PathVariable String employeeCode) {
        return ResponseEntity.ok(attendanceService.getAttendanceLogsByEmployeeCode(employeeCode));
    }

    @GetMapping("/logs/by-date")
    public ResponseEntity<List<AttendanceResponseDTO>> getAttendanceLogsByDate(
            @RequestParam(value = "date") @DateTimeFormat(iso = DateTimeFormat.ISO.DATE) LocalDate date) {

        if (date == null) {
            date = LocalDate.now();
        }

        return ResponseEntity.ok(attendanceService.getAttendanceLogsByDate(date));
    }
    // 5. API: Xóa Log
    @DeleteMapping("/delete-log")
    public ResponseEntity<Map<String, String>> deleteAttendanceLog(@RequestBody Map<String, String> request) {
        try {
            String employeeCode = request.get("employeeCode");
            LocalDate date = LocalDate.parse(request.get("date"));
            attendanceService.deleteAttendanceLogByUserAndDate(employeeCode, date);
            logger.warn("ADMIN ĐÃ XÓA LOG CHẤM CÔNG: {} | {}", employeeCode, date);

            return ResponseEntity.ok(Map.of("message", "Đã xóa thành công log chấm công", "employeeCode", employeeCode));
        } catch (BusinessException e) {
            throw e;
        } catch (Exception e) {
            logger.error("Lỗi xóa log: {}", e.getMessage());
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    // 6. API: Reset tất cả logs hôm nay (Cần logic cụ thể của bạn)
    @PostMapping("/reset")
    public ResponseEntity<Map<String, String>> resetAttendanceLogs() {
        // Chèn logic reset của bạn vào đây, ví dụ: attendanceService.resetAllToday()
        logger.warn("ADMIN ĐÃ THỰC HIỆN RESET ALL LOGS HÔM NAY.");
        return ResponseEntity.ok(Map.of("message", "Reset logs thành công"));
    }


    @GetMapping("/pending-ot")
    public ResponseEntity<List<OtRequestDTO>> getPendingOt(
            @RequestParam(required = false) LocalDate date
    ) {
        if (date == null) {
            date = LocalDate.now();
        }

        List<OtRequestDTO> dtos = overtimeService.getPendingOtRequests(date);

        return ResponseEntity.ok(dtos);
    }

    // 8. API: Duyệt/Từ chối OT
    @PutMapping("/review-ot/{requestId}")
    public ResponseEntity<Map<String, String>> reviewOt(
            @PathVariable Long requestId,
            @RequestBody ReviewOtDTO review,
            Authentication authentication
    ) {
        String principal = authentication.getName();


        String message = overtimeService.reviewOtRequest(requestId, review.getStatus(), review.getNote(), principal);

        return ResponseEntity.ok(Map.of(
                "message", message,
                "requestId", requestId.toString(), // Trả về requestId đã duyệt
                "status", review.getStatus()
        ));
    }

    /**
     * API: Xoá đăng ký khuôn mặt của user
     * POST /api/admin/delete-face
     * Body: { "employeeCode": "EMP001" }
     * Response: { "success": true/false, "error": "..." }
     */
    @PostMapping("/delete-face")
    public ResponseEntity<Map<String, Object>> deleteFaceVector(@RequestBody Map<String, String> request) {
        String employeeCode = request.get("employeeCode");
        if (employeeCode == null || employeeCode.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", "Missing employeeCode"));
        }
        try {
            faceService.deleteFaceVectorByEmployeeCode(employeeCode);
            logger.info(" Deleted face vector for employee: {}", employeeCode);
            return ResponseEntity.ok(Map.of("success", true));
        } catch (BusinessException e) {
            logger.error("Delete face vector failed: {}", e.getMessage());
            return ResponseEntity.badRequest().body(Map.of("success", false, "error", e.getMessage()));
        } catch (Exception e) {
            logger.error("Unexpected error: {}", e.getMessage());
            return ResponseEntity.status(500).body(Map.of("success", false, "error", e.getMessage()));
        }
    }
}