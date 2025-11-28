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
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Optional;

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

    /**
     * Main: Process Check-in / Check-out
     */
    @PostMapping("/process")
    public ResponseEntity<AttendanceResponseDTO> processAttendance(
            @Valid @RequestBody AttendanceRequestDTO request) {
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
    public ResponseEntity<Void> registerFace(@Valid @RequestBody FaceRegisterRequestDTO request) {
        try {
            attendanceService.registerFaceVector(request.getEmployeeCode(), request.getFaceVectorBase64());
            logger.info("✓ Face registered for: {}", request.getEmployeeCode());
            return ResponseEntity.noContent().build();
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
    @PostMapping("/admin/set-time")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, Object>> setAttendanceTime(@RequestBody SetAttendanceTimeDTO request) {
        logger.info("✅ setAttendanceTime called with payload: {}", request);
        try {
            if (request.getEmployeeCode() == null || request.getEmployeeCode().isEmpty()) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Employee code required");
            }

            Users user = usersRepository.findByLoginId(request.getEmployeeCode())
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "Employee not found: " + request.getEmployeeCode()));

            LocalDate workDate = request.getWorkDate() != null ? request.getWorkDate() : LocalDate.now();

            // ✅ STEP 1: Lấy hoặc tạo log
            List<AttendanceLog> existingLogs = attendanceLogRepository
                    .findByUserAndWorkDate(user, workDate);

            AttendanceLog log;
            boolean isNew = false;

            if (!existingLogs.isEmpty()) {
                if (existingLogs.size() > 1) {
                    logger.warn("Found {} records. Keeping newest, deleting others.", existingLogs.size());

                    AttendanceLog newestLog = existingLogs.stream()
                            .max(Comparator.comparing(AttendanceLog::getAttendance_log_id))
                            .orElse(existingLogs.get(0));

                    List<AttendanceLog> logsToDelete = existingLogs.stream()
                            .filter(l -> !l.getAttendance_log_id().equals(newestLog.getAttendance_log_id()))
                            .toList();

                    attendanceLogRepository.deleteAll(logsToDelete);
                    log = newestLog;
                } else {
                    log = existingLogs.get(0);
                }
            } else {
                log = new AttendanceLog();
                log.setUser(user);
                log.setWorkDate(workDate);
                log.setCreatedAt(LocalDateTime.now());
                isNew = true;
            }

            ShiftConfig shiftConfig = shiftConfigRepository.findByShiftName("Morning")
                    .orElseThrow(() -> new BusinessException(ErrorCode.INVALID_INPUT,
                            "Shift config not found"));

            LocalTime shiftStartTime = shiftConfig.getStartTime();
            LocalTime shiftEndTime = shiftConfig.getEndTime();

            // ✅ STEP 2: Gán giờ mới
            if (request.getCheckInTime() != null) {
                log.setCheckInTime(request.getCheckInTime());
                logger.info("✓ Check-in set: {}", request.getCheckInTime().toLocalTime());
            }

            if (request.getCheckOutTime() != null) {
                log.setCheckOutTime(request.getCheckOutTime());
                logger.info("✓ Check-out set: {}", request.getCheckOutTime().toLocalTime());
            }

            // ✅ STEP 3: Tính STATUS theo shift time
            calculateAttendanceStatus(log, shiftStartTime, shiftEndTime);

            // ✅ STEP 4: Xử lý OVERRIDE
            if (request.getOverrideType() != null && !request.getOverrideType().equals("NONE")) {
                applyOverride(log, request.getOverrideType(), request.getReason(), user);
            }

            log.setUpdatedAt(LocalDateTime.now());
            attendanceLogRepository.save(log);

            logger.info("✓ Attendance set for {} | Status: {} | OT: {}min | Override: {}",
                    request.getEmployeeCode(), log.getAttendanceStatus(),
                    log.getOtMinutes(), request.getOverrideType());

            return ResponseEntity.ok(buildResponse(log, isNew));

        } catch (BusinessException e) {
            logger.error("Business error: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            logger.error("Error: {}", e.getMessage());
            return ResponseEntity.status(HttpStatus.BAD_REQUEST)
                    .body(Map.of("error", e.getMessage()));
        }
    }

    /**
     * Admin: Set attendance time for ALL employees (Bulk)
     */
    @PostMapping("/admin/set-time-bulk")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, Object>> setAttendanceTimeBulk(@RequestBody SetAttendanceTimeBulkDTO request) {
        try {
            LocalDate workDate = request.getWorkDate() != null ? request.getWorkDate() : LocalDate.now();
            List<Users> allEmployees = usersRepository.findAll();

            if (allEmployees.isEmpty()) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "No employees found");
            }

            ShiftConfig shiftConfig = shiftConfigRepository.findByShiftName("Morning")
                    .orElseThrow(() -> new BusinessException(ErrorCode.INVALID_INPUT, "Shift config not found"));

            LocalTime shiftStartTime = shiftConfig.getStartTime();
            int successCount = 0;

            for (Users user : allEmployees) {
                List<AttendanceLog> existingLogs = attendanceLogRepository.findByUserAndWorkDate(user, workDate);

                AttendanceLog log = existingLogs.stream().findFirst().orElseGet(() -> {
                    AttendanceLog newLog = new AttendanceLog();
                    newLog.setUser(user);
                    newLog.setWorkDate(workDate);
                    newLog.setCreatedAt(LocalDateTime.now());
                    return newLog;
                });

                log.setAttendanceStatus(null);

                if (request.getCheckInTime() != null) {
                    log.setCheckInTime(request.getCheckInTime());
                    LocalTime checkInTime = request.getCheckInTime().toLocalTime();
                    log.setAttendanceStatus(checkInTime.isAfter(shiftStartTime) ? AttendanceStatus.LATE : AttendanceStatus.ON_TIME);
                }

                if (request.getCheckOutTime() != null) {
                    log.setCheckOutTime(request.getCheckOutTime());
                }

                log.setUpdatedAt(LocalDateTime.now());
                attendanceLogRepository.save(log);
                successCount++;
            }

            logger.info("✓ Bulk set attendance for {} employees on {}", successCount, workDate);

            return ResponseEntity.ok(Map.of(
                    "message", "Attendance time updated for all employees",
                    "totalEmployees", allEmployees.size(),
                    "successCount", successCount,
                    "date", workDate.toString()
            ));
        } catch (Exception e) {
            logger.error("Error setting bulk attendance: {}", e.getMessage());
            return ResponseEntity.status(HttpStatus.BAD_REQUEST)
                    .body(Map.of("error", e.getMessage()));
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
     * Admin: Reset single employee attendance for today
     */
    @PostMapping("/admin/reset-employee")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, String>> resetSingleEmployee(@RequestBody Map<String, String> request) {
        logger.info("✅ resetSingleEmployee called with payload: {}", request);
        try {
            String employeeCode = request.get("employeeCode");

            if (employeeCode == null || employeeCode.trim().isEmpty()) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Employee code required");
            }

            Users user = usersRepository.findByLoginId(employeeCode)
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "Employee not found: " + employeeCode));

            LocalDate today = LocalDate.now();

            List<AttendanceLog> todayLogs = attendanceLogRepository
                    .findByUserAndWorkDate(user, today);

            int deletedCount = 0;
            if (!todayLogs.isEmpty()) {
                attendanceLogRepository.deleteAll(todayLogs);
                deletedCount = todayLogs.size();
                logger.info("✓ Deleted {} record(s) for {} on {}",
                        deletedCount, employeeCode, today);
            } else {
                logger.warn("No records found for {} on {}", employeeCode, today);
            }

            return ResponseEntity.ok(Map.of(
                    "message", "Record deleted for " + employeeCode,
                    "count", String.valueOf(deletedCount)
            ));
        } catch (BusinessException e) {
            logger.error("Business error: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            logger.error("Error resetting single employee: {}", e.getMessage());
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