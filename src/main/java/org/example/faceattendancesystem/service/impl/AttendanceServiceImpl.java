package org.example.faceattendancesystem.service.impl;

import org.springframework.transaction.annotation.Transactional;
import org.springframework.transaction.annotation.Isolation;
import org.example.faceattendancesystem.dto.AttendanceRequestDTO;
import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.dto.ManualOverrideDTO;
import org.example.faceattendancesystem.entity.*;
import org.example.faceattendancesystem.enums.AttendanceOverrideType;
import org.example.faceattendancesystem.enums.AttendanceStatus;
import org.example.faceattendancesystem.enums.OtApprovalStatus;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.AttendanceMapper;
import org.example.faceattendancesystem.repository.*;
import org.example.faceattendancesystem.service.AttendanceService;
import org.example.faceattendancesystem.service.FaceService; // Service mới
import org.example.faceattendancesystem.service.ShiftConfigService; // Service mới
import org.example.faceattendancesystem.service.OvertimeService; // Service OT
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.temporal.ChronoUnit;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class AttendanceServiceImpl implements AttendanceService {
    /**
     * Thống kê tổng số nhân viên đi làm ĐÚNG GIỜ và TRỄ theo ngày
     * @param date ngày cần thống kê
     * @return Map<String, Integer> với key: "ON_TIME", "LATE"
     */
    public Map<String, Integer> getAttendanceSummaryByDay(LocalDate date) {
        List<AttendanceLog> logs = attendanceLogRepository.findAllByWorkDate(date);
        int onTime = 0;
        int late = 0;
        for (AttendanceLog log : logs) {
            if (log.getAttendanceStatus() == AttendanceStatus.ON_TIME) onTime++;
            if (log.getAttendanceStatus() == AttendanceStatus.LATE) late++;
        }
        Map<String, Integer> result = new HashMap<>();
        result.put("ON_TIME", onTime);
        result.put("LATE", late);
        return result;
    }

    /**
     * Thống kê tổng số nhân viên đi làm ĐÚNG GIỜ và TRỄ theo tháng
     * @param year năm
     * @param month tháng (1-12)
     * @return Map<String, Integer> với key: "ON_TIME", "LATE"
     */
    public Map<String, Integer> getAttendanceSummaryByMonth(int year, int month) {
        LocalDate start = LocalDate.of(year, month, 1);
        LocalDate end = start.withDayOfMonth(start.lengthOfMonth());
        List<AttendanceLog> logs = attendanceLogRepository.findAllByWorkDateBetween(start, end);
        int onTime = 0;
        int late = 0;
        for (AttendanceLog log : logs) {
            if (log.getAttendanceStatus() == AttendanceStatus.ON_TIME) onTime++;
            if (log.getAttendanceStatus() == AttendanceStatus.LATE) late++;
        }
        Map<String, Integer> result = new HashMap<>();
        result.put("ON_TIME", onTime);
        result.put("LATE", late);
        return result;
    }

    private static final Logger logger = LoggerFactory.getLogger(AttendanceServiceImpl.class);

    // Dependencies cốt lõi
    @Autowired private UsersRepository usersRepository;
    @Autowired private AttendanceLogRepository attendanceLogRepository;
    @Autowired private AttendanceOverrideRepository attendanceOverrideRepository;
    @Autowired private OtRequestRepository otRequestRepository;
    // Dependencies đã tách
    @Autowired private FaceService faceService;
    @Autowired private ShiftConfigService shiftConfigService;
    @Autowired private OvertimeService overtimeService; // Dùng cho logic OT Lock

    private static final int MAX_CHECKIN_PER_DAY = 3;



    @Override
    @Transactional(isolation = Isolation.SERIALIZABLE)
    public AttendanceResponseDTO processAttendance(AttendanceRequestDTO request) {
        // ⏱️ START PERFORMANCE TRACKING
        long totalStart = System.currentTimeMillis();

        LocalDateTime currentTime = LocalDateTime.now();
        LocalDate today = currentTime.toLocalDate();

        // 1️⃣ DECODE VECTOR
        long step1Start = System.currentTimeMillis();
        byte[] faceVectorBytes;
        try {
            faceVectorBytes = Base64.getDecoder().decode(request.getFaceVectorBase64());
        } catch (IllegalArgumentException e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid Base64 face vector");
        }
        long step1Time = System.currentTimeMillis() - step1Start;
        logger.info("⏱️ Step 1 (Decode): {}ms", step1Time);

        // 2️⃣ FIND OR VERIFY USER
        long step2Start = System.currentTimeMillis();
        Users user;
        if (request.getEmployeeCode() != null && !request.getEmployeeCode().isBlank()) {
            user = usersRepository.findByLoginId(request.getEmployeeCode())
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "Không tìm thấy nhân viên: " + request.getEmployeeCode()));

            if (!faceService.verifyFaceVector(user, faceVectorBytes)) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Xác thực khuôn mặt thất bại");
            }
        } else {
            user = faceService.findUserByFaceVector(faceVectorBytes);
        }
        long step2Time = System.currentTimeMillis() - step2Start;
        logger.info("⏱️ Step 2 (Find/Verify User): {}ms", step2Time);

        // 3️⃣ QUERY TODAY'S LOGS
        long step3Start = System.currentTimeMillis();
        List<AttendanceLog> logs = attendanceLogRepository.findByUserAndWorkDate(user, today);
        long step3Time = System.currentTimeMillis() - step3Start;
        logger.info("⏱️ Step 3 (Query Logs): {}ms", step3Time);

        AttendanceLog todayLog = logs.isEmpty() ? null : logs.get(0);

        // 4️⃣ CHECK OVERRIDE - LOGIC MỚI
        //  Chỉ BLOCK check-in khi đã override
        //  ALLOW check-out ngay cả khi override (nếu chưa check-out)
        if (todayLog != null && Boolean.TRUE.equals(todayLog.isOverridden())) {
            // Nếu đã override và đã check-out rồi → Block hoàn toàn
            if (todayLog.getCheckOutTime() != null) {
                logger.info(" BLOCKED ATTENDANCE: {} đã được Admin sửa tay và đã check-out → Không cho phép quét mặt thêm!", 
                        user.getEmployeeCode());
                todayLog.setUpdatedAt(currentTime);
                attendanceLogRepository.save(todayLog);
                long totalTime = System.currentTimeMillis() - totalStart;
                logger.info("⏱️ TOTAL TIME: {}ms (Override blocked - fully completed)", totalTime);
                return AttendanceMapper.toResponseDTO(todayLog);
            }
            // Nếu đã override nhưng chưa check-out → ALLOW check-out
            else {
                logger.info(" Override detected nhưng chưa check-out → Cho phép check-out cho {}", 
                        user.getEmployeeCode());
                // Tiếp tục xử lý check-out bình thường
            }
        }

        // 5️⃣ CHECK ONGOING LOG
        long step5Start = System.currentTimeMillis();
        Optional<AttendanceLog> ongoingLog = attendanceLogRepository
                .findByUserAndWorkDateAndCheckOutTimeIsNull(user, today);
        long step5Time = System.currentTimeMillis() - step5Start;
        logger.info("⏱️ Step 5 (Check Ongoing): {}ms", step5Time);

        AttendanceResponseDTO result;
        if (ongoingLog.isPresent()) {
            AttendanceLog log = ongoingLog.get();
            LocalDateTime checkInTime = log.getCheckInTime();
            LocalDateTime now = LocalDateTime.now();
            long minutesSinceCheckIn = ChronoUnit.MINUTES.between(checkInTime, now);

            if (minutesSinceCheckIn < 1) {
                logger.info("⏭️ BỎ QUA CHECK-OUT NHẦM: {} chỉ mới làm {} phút",
                        user.getEmployeeCode(), minutesSinceCheckIn);
                log.setUpdatedAt(now);
                attendanceLogRepository.save(log);
                result = AttendanceMapper.toResponseDTO(log);
            } else {
                logger.info(" Cho phép CHECK-OUT cho {}", user.getEmployeeCode());
                result = processCheckOut(user, log, now);
            }
        } else {
            logger.info("Chưa có log hôm nay → Tạo CHECK-IN mới cho {}", user.getEmployeeCode());
            result = processCheckIn(user, currentTime);
        }

        // ⏱️ TOTAL TIME
        long totalTime = System.currentTimeMillis() - totalStart;
        logger.info("⏱️ ========================================");
        logger.info("⏱️ TOTAL PROCESS TIME: {}ms", totalTime);
        logger.info("⏱️   - Decode Vector: {}ms ({}%)", step1Time, step1Time * 100 / totalTime);
        logger.info("⏱️   - Find/Verify User: {}ms ({}%)", step2Time, step2Time * 100 / totalTime);
        logger.info("⏱️   - Query Logs: {}ms ({}%)", step3Time, step3Time * 100 / totalTime);
        logger.info("⏱️   - Check Ongoing: {}ms ({}%)", step5Time, step5Time * 100 / totalTime);
        logger.info("⏱️ ========================================");

        return result;
    }

    private AttendanceResponseDTO processCheckIn(Users user, LocalDateTime checkInTime) {
        LocalDate today = checkInTime.toLocalDate();
        LocalTime checkInTimeOnly = checkInTime.toLocalTime();
        LocalTime shiftStart = shiftConfigService.getShiftStartTime(); // Sử dụng Shift Service

        List<AttendanceLog> adminSetLogs = attendanceLogRepository.findByUserAndWorkDate(user, today);
        if (!adminSetLogs.isEmpty()) {
            AttendanceLog adminLog = adminSetLogs.get(0);
            logger.info("ADMIN ĐÃ SET SẴN CHO {} NGÀY {} → KHÔNG GHI ĐÈ!", user.getEmployeeCode(), today);
            return AttendanceMapper.toResponseDTO(adminLog);
        }

        Optional<AttendanceLog> existingLog = attendanceLogRepository
                .findByUserAndWorkDateAndCheckOutTimeIsNull(user, today);
        if (existingLog.isPresent()) {
            AttendanceLog log = existingLog.get();
            logger.info("ĐÃ CHECK-IN TRƯỚC ĐÓ {} → KHÔNG TẠO MỚI", checkInTimeOnly);
            return AttendanceMapper.toResponseDTO(log);
        }

        long todayCheckIns = attendanceLogRepository.findByUserAndWorkDate(user, today).size();
        if (todayCheckIns >= MAX_CHECKIN_PER_DAY) {
            throw new BusinessException(ErrorCode.INVALID_INPUT,
                    "Đã đạt giới hạn check-in hôm nay (" + MAX_CHECKIN_PER_DAY + " lần)");
        }

        AttendanceLog newLog = new AttendanceLog();
        newLog.setUser(user);
        newLog.setWorkDate(today);
        newLog.setCheckInTime(checkInTime);
        newLog.setCreatedAt(LocalDateTime.now());
        newLog.setUpdatedAt(LocalDateTime.now());
        newLog.setOtMinutes(0);
        newLog.setTotalWorkingMinutes(0);

        newLog.setOtApprovalStatus(OtApprovalStatus.PENDING);

        boolean isLate = checkInTimeOnly.isAfter(shiftStart);
        newLog.setAttendanceStatus(isLate ? AttendanceStatus.LATE : AttendanceStatus.ON_TIME);

        logger.info("CHECK-IN {} | {} | Giờ vào: {} | Ca bắt đầu: {}",
                isLate ? "MUỘN" : "ĐÚNG GIỜ", user.getEmployeeCode(), checkInTimeOnly, shiftStart);

        AttendanceLog savedLog = attendanceLogRepository.save(newLog);

        logger.info("CHECK-IN THÀNH CÔNG | {} ({}) | Thời gian: {} | Trạng thái: {} | OT Status: PENDING",
                user.getEmployeeCode(), user.getFullName(), checkInTimeOnly,
                savedLog.getAttendanceStatus().getDisplayName());

        return AttendanceMapper.toResponseDTO(savedLog);
    }

    private AttendanceResponseDTO processCheckOut(Users user, AttendanceLog log, LocalDateTime currentTime) {
        LocalTime checkOutTimeOnly = currentTime.toLocalTime();
        LocalDate today = currentTime.toLocalDate();

        // Dependencies
        // @Autowired private OtRequestRepository otRequestRepository; // Giữ nguyên khai báo
        // @Autowired private OvertimeService overtimeService;
        // @Autowired private ShiftConfigService shiftConfigService;

        LocalTime shiftStart = shiftConfigService.getShiftStartTime();
        LocalTime shiftEnd = shiftConfigService.getShiftEndTime();

        // Lấy thông tin OT đã xin (CẦN CHO CẢ COOLDOWN VÀ TÍNH TOÁN)
        // Giả định hàm này trả về 0.0 nếu không có đơn xin OT
        double requestedOtHours = overtimeService.getRequestedOtHours(user, today);
        int requestedOtMinutes = (int) (requestedOtHours * 60);

        // ===============================================
        // 1. LOGIC KHÓA COOLDOWN OT (CASE 3: 10 phút sau Shift End)
        // ===============================================
        if (requestedOtMinutes > 0) {
            LocalTime otCooldownEnd = shiftEnd.plusMinutes(10); // Ví dụ: 17:10

            if (checkOutTimeOnly.isAfter(shiftEnd) && checkOutTimeOnly.isBefore(otCooldownEnd)) {
                logger.warn("BLOCKED CHECK-OUT: User {} is in OT Cooldown period ({} - {}).",
                        user.getEmployeeCode(), shiftEnd, otCooldownEnd);

                throw new BusinessException(
                        ErrorCode.OT_LOCK_ACTIVE,
                        "⌛ Vui lòng chờ 10 phút (Cooldown OT) để tránh Check-out nhầm."
                );
            }
        }

        // ===============================================
        // 2. LOGIC OT PENDING - REMOVED (cho phép check-out bình thường)
        // ===============================================
        // Lý do bỏ: User cần check-out dù OT pending
        // OT sẽ được tính ở CASE 4, admin duyệt sau

        // Ghi nhận Check-out Time sau khi vượt qua tất cả các Khóa
        log.setCheckOutTime(currentTime);

        LocalTime checkInTimeOnly = log.getCheckInTime().toLocalTime();

        // ===============================================
        // 4. CALCULATE OT (CASE 4: Tính OT - dù không xin nhưng chờ admin duyệt)
        // ===============================================
        int otMinutes = 0;
        OtApprovalStatus otApprovalStatus = OtApprovalStatus.APPROVED; // Mặc định là Approved nếu không có OT

        if (checkOutTimeOnly.isAfter(shiftEnd)) {
            // 1. Tính thời gian làm thêm thực tế
            long actualOtMinutes = ChronoUnit.MINUTES.between(shiftEnd, checkOutTimeOnly);

            //  LOGIC MỚI: Tính OT dù không xin, nhưng chờ admin duyệt
            // Đặt trạng thái PENDING cho bất kỳ OT nào phát sinh sau Shift End
            otApprovalStatus = OtApprovalStatus.PENDING;

            // Nếu có đơn xin OT (requestedOtMinutes > 0)
            if (requestedOtMinutes > 0) {
                if (actualOtMinutes >= requestedOtMinutes) {
                    // Check-out Trễ hơn/Bằng giờ đã xin (Giới hạn OTMinutes bằng thời gian đã xin)
                    otMinutes = requestedOtMinutes;
                    logger.info(" OT limited to requested time: {} minutes", otMinutes);
                } else {
                    // Check-out Sớm hơn giờ đã xin (Ghi nhận OTMinutes bằng thời gian thực tế)
                    otMinutes = (int) actualOtMinutes;
                    logger.info(" OT recorded at actual work time: {} minutes", otMinutes);
                }
            } else {
                //  KHÔNG xin OT, nhưng vẫn tính OT thực tế (chờ admin duyệt)
                otMinutes = (int) actualOtMinutes;
                logger.info(" OT detected without request: {} minutes (pending admin approval)", otMinutes);
            }

        }

        log.setOtMinutes(otMinutes);
        if (!log.isOverridden()) {
            log.setOtApprovalStatus(otApprovalStatus);
        } else if (otMinutes > 0) {
            // Nếu đã sửa tay (overridden) và có OT, giữ trạng thái là PENDING để Admin xem xét
            log.setOtApprovalStatus(OtApprovalStatus.PENDING);
        }


        // ============ CALCULATE TOTAL WORKING MINUTES ============
        long totalMinutes = ChronoUnit.MINUTES.between(log.getCheckInTime(), log.getCheckOutTime());
        log.setTotalWorkingMinutes((int) totalMinutes);

        // ============ DETERMINE ATTENDANCE STATUS (CASE 1) ============
        boolean isLate = checkInTimeOnly.isAfter(shiftStart.plusMinutes(15));
        boolean isEarlyLeave = checkOutTimeOnly.isBefore(shiftEnd.minusMinutes(15));

        if (isLate && isEarlyLeave) {
            log.setAttendanceStatus(AttendanceStatus.LATE_EARLY_LEAVE);
        } else if (isLate) {
            log.setAttendanceStatus(AttendanceStatus.LATE);
        } else if (checkOutTimeOnly.isBefore(shiftEnd)) {
            // Nếu Check-out TRƯỚC Shift End (bao gồm cả Early Leave 15 phút và ít hơn)
            log.setAttendanceStatus(AttendanceStatus.EARLY_LEAVE);
        } else {
            // Đã qua Shift End (có thể có OT) hoặc ngay Shift End
            log.setAttendanceStatus(AttendanceStatus.FULL_TIME);
        }

        log.setUpdatedAt(LocalDateTime.now());
        AttendanceLog savedLog = attendanceLogRepository.save(log);

        logger.info("CHECK-OUT THÀNH CÔNG | {} ({}) | In: {} | Out: {} | Status: {} | OT: {} mins",
                user.getEmployeeCode(), user.getFullName(), checkInTimeOnly, checkOutTimeOnly,
                savedLog.getAttendanceStatus().getDisplayName(), savedLog.getOtMinutes());

        return AttendanceMapper.toResponseDTO(savedLog);
    }

    @Override
    public org.springframework.data.domain.Page<AttendanceResponseDTO> getAllAttendanceLogs(org.springframework.data.domain.Pageable pageable) {
        //  OPTIMIZED: Pagination để tránh load hàng ngàn records
        org.springframework.data.domain.Page<AttendanceLog> logsPage = attendanceLogRepository.findAll(pageable);

        return logsPage.map(AttendanceMapper::toResponseDTO);
    }

    @Override
    @Deprecated
    public List<AttendanceResponseDTO> getAllAttendanceLogs() {
        // 1. Lấy tất cả Logs (Entities)
        List<AttendanceLog> logs = attendanceLogRepository.findAll();

        // 2. Chuyển đổi sang DTO và trả về
        return logs.stream()
                .map(AttendanceMapper::toResponseDTO)
                .collect(Collectors.toList());
    }

    @Override
    public List<AttendanceResponseDTO> getAttendanceLogsByEmployeeCode(String employeeCode) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                        "Employee not found: " + employeeCode));

        // 1. Lấy Logs theo User
        List<AttendanceLog> logs = attendanceLogRepository.findAllByUser(user);

        // 2. Chuyển đổi sang DTO và trả về
        return logs.stream()
                .map(AttendanceMapper::toResponseDTO)
                .collect(Collectors.toList());
    }

    @Override
    @Transactional
    public AttendanceResponseDTO manualOverrideAttendance(ManualOverrideDTO dto) {
        Users user = usersRepository.findByLoginId(dto.employeeCode())
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Không tìm thấy nhân viên"));

        LocalDate date = LocalDate.parse(dto.date());

        AttendanceLog log = attendanceLogRepository.findByUserAndWorkDate(user, date)
                .stream()
                .findFirst()
                .orElse(new AttendanceLog());

        // Logic Override đã được đơn giản hóa
        if (log.getAttendance_log_id() == null) {
            log.setUser(user);
            log.setWorkDate(date);
            log.setCreatedAt(LocalDateTime.now());
        }

        //  UPDATE: Sửa check-in time
        if (dto.checkInTime() != null && !dto.checkInTime().isBlank()) {
            log.setCheckInTime(LocalDateTime.of(date, LocalTime.parse(dto.checkInTime())));
        }

        //  UPDATE: Sửa check-out time
        if (dto.checkOutTime() != null && !dto.checkOutTime().isBlank()) {
            log.setCheckOutTime(LocalDateTime.of(date, LocalTime.parse(dto.checkOutTime())));
        }

        //  UPDATE: Sửa status (CÓ VALIDATION)
        if (dto.status() != null && !dto.status().isBlank()) {
            AttendanceStatus newStatus = AttendanceStatus.valueOf(dto.status());
            
            //  VALIDATION: Nếu status yêu cầu check-out nhưng chưa có → auto-set to shift end
            boolean statusRequiresCheckOut = (newStatus == AttendanceStatus.FULL_TIME || 
                                              newStatus == AttendanceStatus.EARLY_LEAVE || 
                                              newStatus == AttendanceStatus.LATE_EARLY_LEAVE);
            
            if (statusRequiresCheckOut && log.getCheckOutTime() == null) {
                //  FIX #7: Auto-set checkout to shift end
                LocalTime shiftEnd = shiftConfigService.getShiftEndTime();
                log.setCheckOutTime(LocalDateTime.of(date, shiftEnd));
                logger.info(" Auto-set checkout to shift end ({}) for status {}", shiftEnd, newStatus);
            }
            
            log.setAttendanceStatus(newStatus);
        }

        //  VALIDATION: Double-check after all updates
        boolean hasCheckOut = log.getCheckOutTime() != null;

        //  RECALCULATE: totalWorkingMinutes (nếu sửa check-in/check-out)
        if (log.getCheckInTime() != null && log.getCheckOutTime() != null) {
            long totalMinutes = ChronoUnit.MINUTES.between(log.getCheckInTime(), log.getCheckOutTime());
            log.setTotalWorkingMinutes((int) totalMinutes);
            logger.info(" Recalculated totalWorkingMinutes: {} minutes", totalMinutes);
        }

        log.setNote("Admin sửa tay: " + dto.reason());
        log.setUpdatedAt(LocalDateTime.now());
        log.setOtApprovalStatus(OtApprovalStatus.APPROVED); // Admin sửa tay = tự động duyệt

        //  FIX: Chỉ set isOverridden = true nếu THỰC SỰ sửa tay giờ hoặc status
        // Không set này nếu chỉ thêm note
        boolean actuallyModified = (dto.checkInTime() != null && !dto.checkInTime().isBlank())
                                || (dto.checkOutTime() != null && !dto.checkOutTime().isBlank())
                                || (dto.status() != null && !dto.status().isBlank());

        if (actuallyModified) {
            log.setOverridden(true);
        }

        // Lưu Log trước khi tạo Override Record
        AttendanceLog savedLog = attendanceLogRepository.save(log);

        //  TẠO AUDIT RECORD
        AttendanceOverride override = new AttendanceOverride();
        override.setAttendanceLog(savedLog);
        override.setOverrideType(AttendanceOverrideType.MANUAL_ENTRY);
        override.setReason(dto.reason());
        override.setAppliedBy("ADMIN");
        override.setCreatedAt(LocalDateTime.now());

        attendanceOverrideRepository.save(override);

        logger.warn(" ADMIN SỬA TAY CHẤM CÔNG: {} | {} | {} | Lý do: {}",
                user.getEmployeeCode(), date, dto.status(), dto.reason());

        return AttendanceMapper.toResponseDTO(savedLog);
    }

    @Override
    public List<AttendanceResponseDTO> getTodaySummary() {
        LocalDate today = LocalDate.now();
        return attendanceLogRepository.findByWorkDate(today).stream()
                .sorted(Comparator.comparing(l -> l.getUser().getEmployeeCode()))
                .map(AttendanceMapper::toResponseDTO)
                .toList();
    }


    @Override
    @Transactional
    public void deleteAttendanceLogByUserAndDate(String employeeCode, LocalDate date) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElse(usersRepository.findByEmployeeCode(employeeCode)
                        .orElseThrow(
                                () -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Không tìm thấy nhân viên")));
        
        // Lấy tất cả logs của user trong ngày
        List<AttendanceLog> logs = attendanceLogRepository.findByUserAndWorkDate(user, date);
        
        for (AttendanceLog log : logs) {
            // Nếu log đã bị override, xóa tất cả override records trước
            if (log.isOverridden()) {
                attendanceOverrideRepository.deleteByAttendanceLog(log);
                log.setOverridden(false);
                attendanceLogRepository.save(log);
                logger.warn(" Deleted override records for {} on {}", employeeCode, date);
            }
        }
        
        //  Xóa attendance log
        attendanceLogRepository.deleteByUserAndWorkDate(user, date);
        logger.warn(" Deleted attendance log for {} on {}", employeeCode, date);
    }
//    @Override
//    public List<AttendanceLog> getLogsWithPendingOt(LocalDate date) {
//        List<AttendanceLog> allLogs = attendanceLogRepository.findByWorkDate(date);
//
//        // Logic cũ của bạn: Lấy tất cả PENDING và đã Check-out
//        return allLogs.stream()
//                .filter(log -> log.getOtApprovalStatus() == OtApprovalStatus.PENDING)
//                .filter(log -> log.getCheckOutTime() != null)
//                .collect(Collectors.toList());
//    }
@Override
public List<AttendanceResponseDTO> getAttendanceLogsByDate(LocalDate date) {
    if (date == null) {
        date = LocalDate.now();
    }

    List<AttendanceLog> logs = attendanceLogRepository.findByWorkDateWithUser(date);

    //  THÊM LOG NÀY ĐỂ XÁC NHẬN SỐ LƯỢNG BẢN GHI
    logger.info("Logs retrieved for date {}: {}", date, logs.size());

    return logs.stream()
            .map(AttendanceMapper::toResponseDTO)
            .collect(Collectors.toList());
}

/**
 * Lấy danh sách log chấm công trong khoảng ngày (dùng cho chi tiết theo tháng)
 */
@Override
public List<AttendanceResponseDTO> getAttendanceLogsByDateRange(LocalDate start, LocalDate end) {
    if (start == null || end == null) {
        throw new IllegalArgumentException("Start and end date must not be null");
    }
    List<AttendanceLog> logs = attendanceLogRepository.findAllByWorkDateBetweenWithUser(start, end);
    logger.info("Logs retrieved for range {} - {}: {}", start, end, logs.size());
    return logs.stream()
            .map(AttendanceMapper::toResponseDTO)
            .collect(Collectors.toList());
}

}