package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
import org.example.faceattendancesystem.dto.*;
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.ShiftConfig;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.AttendanceStatus;
import org.example.faceattendancesystem.enums.AttendanceOverrideType;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.repository.AttendanceLogRepository;
import org.example.faceattendancesystem.repository.AttendanceOverrideRepository;
import org.example.faceattendancesystem.repository.ShiftConfigRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.AttendanceService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.temporal.ChronoUnit;
import java.util.*;

@RestController
@RequestMapping("/api/attendance")
public class AttendanceController {

    private final Logger logger = LoggerFactory.getLogger(AttendanceController.class);

    @Autowired
    private ShiftConfigRepository shiftConfigRepository;
    @Autowired
    private UsersRepository usersRepository;
    @Autowired
    private AttendanceService attendanceService;
    @Autowired
    private AttendanceLogRepository attendanceLogRepository;
    @Autowired
    private AttendanceOverrideRepository attendanceOverrideRepository;
    /**
     * Main: Process Check-in / Check-out
     */
    @PostMapping("/process")
    public ResponseEntity<AttendanceResponseDTO> processAttendance(
             @RequestBody AttendanceRequestDTO request) {
        try {
            AttendanceResponseDTO response = attendanceService.processAttendance(request);
            return ResponseEntity.ok(response);
        } catch (BusinessException e) {
            logger.warn(e.getMessage());
            throw e;
        }
    }

    /**
     * Admin: Register face vector
     */
    @PostMapping("/admin/register-face")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, Object>> registerFace(@Valid @RequestBody FaceRegisterRequestDTO request) {
        try {
            // Register face with mask support
            attendanceService.registerFaceVectorWithMask(
                    request.getEmployeeCode(),
                    request.getFaceVectorBase64(),
                    request.getUpperFaceVector()  // ← NEW
            );

            boolean hasMaskSupport = request.getUpperFaceVector() != null
                    && !request.getUpperFaceVector().isEmpty();

            logger.info("✓ Face registered for: {} (mask support: {})",
                    request.getEmployeeCode(), hasMaskSupport);

            Map<String, Object> response = new HashMap<>();
            response.put("success", true);
            response.put("hasMaskSupport", hasMaskSupport);

            return ResponseEntity.ok(response);

        } catch (BusinessException e) {
            logger.error("Face registration failed: {}", e.getMessage());
            throw e;
        }
    }

    /**
     * Admin: Set shift time (Global)
     */
    @PostMapping("/admin/set-shift-time")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<?> setShiftTime(@RequestBody Map<String, String> request) {
        logger.info("=== SET SHIFT TIME REQUEST ===");
        logger.info("Request body: {}", request);

        try {
            String startTime = request.get("startTime");
            String endTime = request.get("endTime");

            if (startTime == null || endTime == null) {
                return ResponseEntity.badRequest()
                        .body(Map.of("error", "startTime and endTime are required"));
            }

            logger.info("Setting shift time: {} - {}", startTime, endTime);

            boolean result = attendanceService.setGlobalShiftTime(startTime, endTime);

            if (result) {
                return ResponseEntity.ok()
                        .body(Map.of("message", "Shift time updated successfully"));
            } else {
                return ResponseEntity.badRequest()
                        .body(Map.of("error", "Failed to update shift time"));
            }

        } catch (Exception e) {
            logger.error("Error in setShiftTime controller: {}", e.getMessage(), e);
            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }

    /**
     * Admin: Set attendance time for single employee
     */
    // API MỚI : Admin sửa tay chấm công (HOÀN HẢO HƠN /admin/set-time)
    @PostMapping("/admin/override")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<AttendanceResponseDTO> manualOverride(@Valid @RequestBody ManualOverrideDTO dto) {
        try {
            AttendanceResponseDTO result = attendanceService.manualOverrideAttendance(dto);
            logger.warn("ADMIN ĐÃ SỬA TAY CHẤM CÔNG: {} | {} | {} | Lý do: {}",
                    dto.employeeCode(), dto.date(), dto.status(), dto.reason());
            return ResponseEntity.ok(result);
        } catch (BusinessException e) {
            logger.error("Override failed: {}", e.getMessage());
            throw e;
        }
    }

    // API 2: Lấy tổng hợp chấm công hôm nay (CHO MÀN HÌNH LỚN Ở CỔNG)
    @GetMapping("/today-summary")
    public ResponseEntity<List<AttendanceResponseDTO>> getTodaySummary() {
        try {
            List<AttendanceResponseDTO> summary = attendanceService.getTodaySummary();
            logger.info("Truy xuất tổng hợp chấm công hôm nay: {} nhân viên", summary.size());
            return ResponseEntity.ok(summary);
        } catch (Exception e) {
            logger.error("Lỗi lấy today summary: {}", e.getMessage());
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(List.of());
        }
    }

    // API  3: Xóa log chấm công của 1 nhân viên 1 ngày (khi cần sửa lại từ đầu)
    @DeleteMapping("/admin/delete-log")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, String>> deleteAttendanceLog(@RequestBody Map<String, String> request) {
        try {
            String employeeCode = request.get("employeeCode");
            LocalDate date = LocalDate.parse(request.get("date"));

            if (employeeCode == null || date == null) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "employeeCode và date là bắt buộc");
            }

            attendanceService.deleteAttendanceLogByUserAndDate(employeeCode, date);
            logger.warn("ADMIN ĐÃ XÓA LOG CHẤM CÔNG: {} | {}", employeeCode, date);

            return ResponseEntity.ok(Map.of(
                    "message", "Đã xóa thành công log chấm công",
                    "employeeCode", employeeCode,
                    "date", date.toString()
            ));
        } catch (BusinessException e) {
            throw e;
        } catch (Exception e) {
            logger.error("Lỗi xóa log: {}", e.getMessage());
            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }
    @DeleteMapping("/admin/test/clean-log/{id}")
    public ResponseEntity<?> cleanLogForTest(@PathVariable Long id) {
        attendanceOverrideRepository.deleteByAttendanceLogId(id); // xóa override trước
        attendanceLogRepository.deleteById(id);                   // xóa log
        return ResponseEntity.ok("ĐÃ DỌN SẠCH LOG " + id + " – TEST THOẢI MÁI!");
    }
    // API  4: Public - Hiển thị thông tin ca làm việc + số người đã check-in hôm nay
    @GetMapping("/public/dashboard")
    public ResponseEntity<Map<String, Object>> getPublicDashboard() {
        try {
            LocalDate today = LocalDate.now();
            long totalEmployees = usersRepository.count();
            long checkedInToday = attendanceLogRepository.countByWorkDate(today);

            Map<String, String> shift = attendanceService.getCurrentShiftTime();

            Map<String, Object> dashboard = Map.of(
                    "date", today.toString(),
                    "totalEmployees", totalEmployees,
                    "checkedInToday", checkedInToday,
                    "absentToday", totalEmployees - checkedInToday,
                    "shiftStart", shift.getOrDefault("startTime", "08:00"),
                    "shiftEnd", shift.getOrDefault("endTime", "17:00"),
                    "message", "Chào mừng đến công ty! Chúc một ngày làm việc hiệu quả!"
            );

            logger.info("Public dashboard accessed: {}/{} đã check-in", checkedInToday, totalEmployees);
            return ResponseEntity.ok(dashboard);
        } catch (Exception e) {
            logger.error("Lỗi public dashboard: {}", e.getMessage());
            return ResponseEntity.ok(Map.of(
                    "date", LocalDate.now().toString(),
                    "totalEmployees", 0,
                    "checkedInToday", 0,
                    "absentToday", 0,
                    "shiftStart", "08:00",
                    "shiftEnd", "17:00",
                    "message", "Hệ thống đang bảo trì..."
            ));
        }
    }


    /**
     * Admin: Reset ALL attendance for today
     */
    @PostMapping("/admin/reset")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, String>> resetAttendanceLogs() {
        try {
            LocalDate today = LocalDate.now();
            List<AttendanceLog> todayLogs = attendanceLogRepository.findByWorkDate(today);

            int count = todayLogs.size();
            attendanceLogRepository.deleteAll(todayLogs);

            logger.info("✓ Reset {} attendance logs for today", count);

            return ResponseEntity.ok(Map.of(
                    "message", "Reset " + count + " logs successfully",
                    "count", String.valueOf(count)
            ));
        } catch (Exception e) {
            logger.error("Error resetting attendance logs: {}", e.getMessage());
            return ResponseEntity.status(HttpStatus.BAD_REQUEST)
                    .body(Map.of("error", e.getMessage()));
        }
    }



    /**
     * Get all attendance logs
     */
    @GetMapping("/admin/logs")
    public ResponseEntity<List<AttendanceLog>> getAllAttendanceLogs() {
        return ResponseEntity.ok(attendanceService.getAllAttendanceLogs());
    }

    /**
     * Get attendance logs by employee
     */
    @GetMapping("/admin/logs/{employeeCode}")
    public ResponseEntity<List<AttendanceLog>> getAttendanceLogsByEmployee(@PathVariable String employeeCode) {
        return ResponseEntity.ok(attendanceService.getAttendanceLogsByEmployeeCode(employeeCode));
    }

    // ✅ Helper: Tính STATUS theo shift time
    private void calculateAttendanceStatus(AttendanceLog log, LocalTime shiftStart, LocalTime shiftEnd) {
        AttendanceStatus status = null;

        // Nếu có check-in
        if (log.getCheckInTime() != null) {
            LocalTime checkInTime = log.getCheckInTime().toLocalTime();

            if (checkInTime.isAfter(shiftStart)) {
                status = AttendanceStatus.LATE;
                logger.info("Check-in {} > {} → LATE", checkInTime, shiftStart);
            } else {
                status = AttendanceStatus.ON_TIME;
                logger.info("Check-in {} <= {} → ON_TIME", checkInTime, shiftStart);
            }
        }

        // Nếu có check-out
        if (log.getCheckOutTime() != null) {
            LocalTime checkOutTime = log.getCheckOutTime().toLocalTime();

            // Tính OT
            if (checkOutTime.isAfter(shiftEnd)) {
                long otMinutes = ChronoUnit.MINUTES.between(shiftEnd, checkOutTime);
                log.setOtMinutes((int) otMinutes);
                logger.info("✓ OT: {} minutes", otMinutes);
            }

            // Cập nhật status
            if (checkOutTime.isBefore(shiftEnd)) {
                if (status == AttendanceStatus.LATE) {
                    log.setAttendanceStatus(AttendanceStatus.LATE_EARLY_LEAVE);
                } else {
                    log.setAttendanceStatus(AttendanceStatus.EARLY_LEAVE);
                }
            } else {
                if (status == AttendanceStatus.ON_TIME) {
                    log.setAttendanceStatus(AttendanceStatus.FULL_TIME);
                } else {
                    log.setAttendanceStatus(status);
                }
            }
            logger.info("✓ Check-out: {} | Final Status: {}", checkOutTime, log.getAttendanceStatus());
        } else if (status != null) {
            log.setAttendanceStatus(status);
        }
    }

    // ✅ Helper: Áp dụng OVERRIDE
    private void applyOverride(AttendanceLog log, String overrideTypeStr, String reason, Users admin) {
        try {
            AttendanceOverrideType overrideType = AttendanceOverrideType.valueOf(overrideTypeStr.toUpperCase());

            switch (overrideType) {
                case EXCUSE_LATE:
                    if (log.getAttendanceStatus() == AttendanceStatus.LATE) {
                        log.setAttendanceStatus(AttendanceStatus.ON_TIME);
                        logger.info("✓ Override EXCUSE_LATE: LATE → ON_TIME");
                    } else if (log.getAttendanceStatus() == AttendanceStatus.LATE_EARLY_LEAVE) {
                        log.setAttendanceStatus(AttendanceStatus.EARLY_LEAVE);
                        logger.info("✓ Override EXCUSE_LATE: LATE_EARLY_LEAVE → EARLY_LEAVE");
                    }
                    break;

                case OT:
                    logger.info("✓ Override OT: {} minutes approved", log.getOtMinutes());
                    break;

                case CORRECTION:
                    logger.info("✓ Override CORRECTION: Status {} kept", log.getAttendanceStatus());
                    break;

                case NONE:
                    break;
            }
        } catch (IllegalArgumentException e) {
            logger.warn("Invalid override type: {}", overrideTypeStr);
        }
    }
    @GetMapping("/admin/shift-time")
    public ResponseEntity<?> getCurrentShiftTime() {
        try {
            Map<String, String> shiftTime = attendanceService.getCurrentShiftTime();
            return ResponseEntity.ok(shiftTime);
        } catch (Exception e) {
            logger.error("Error getting shift time: {}", e.getMessage(), e);
            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }
    @GetMapping("/shift-time")
    public ResponseEntity<?> getPublicShiftTime() {
        try {
            logger.info("Getting shift time for public display...");

            List<ShiftConfig> configs = shiftConfigRepository.findAll();

            if (!configs.isEmpty()) {
                ShiftConfig config = configs.get(0);
                logger.info("Found shift config: {} - {}", config.getStartTime(), config.getEndTime());

                return ResponseEntity.ok(Map.of(
                        "startTime", config.getStartTime().toString(),
                        "endTime", config.getEndTime().toString(),
                        "updatedAt", config.getUpdatedAt() != null ? config.getUpdatedAt().toString() : "Unknown",
                        "status", "active"
                ));
            } else {
                logger.info("No shift config found, returning default");
                return ResponseEntity.ok(Map.of(
                        "startTime", "08:00",
                        "endTime", "17:00",
                        "updatedAt", "Default",
                        "status", "default"
                ));
            }

        } catch (Exception e) {
            logger.error("❌ Error getting public shift time: {}", e.getMessage(), e);
            // Return default even on error
            return ResponseEntity.ok(Map.of(
                    "startTime", "08:00",
                    "endTime", "17:00",
                    "updatedAt", "Error",
                    "status", "error"
            ));
        }
    }

    // ✅ Helper: Build response
    private Map<String, Object> buildResponse(AttendanceLog log, boolean isNew) {
        return Map.of(
                "message", "Cập nhật giờ chấm công thành công",
                "employeeCode", log.getUser().getEmployeeCode(),
                "date", log.getWorkDate().toString(),
                "status", log.getAttendanceStatus() != null ? log.getAttendanceStatus().toString() : "N/A",
                "checkInTime", log.getCheckInTime() != null ? log.getCheckInTime().toString() : "N/A",
                "checkOutTime", log.getCheckOutTime() != null ? log.getCheckOutTime().toString() : "N/A",
                "otMinutes", log.getOtMinutes() != null ? log.getOtMinutes() : 0,
                "action", isNew ? "CREATED" : "UPDATED"
        );
    }
}