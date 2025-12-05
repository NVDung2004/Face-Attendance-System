package org.example.faceattendancesystem.service.impl;

import jakarta.transaction.Transactional;
import org.example.faceattendancesystem.dto.AttendanceRequestDTO;
import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.dto.ManualOverrideDTO;
import org.example.faceattendancesystem.entity.*;
import org.example.faceattendancesystem.enums.AttendanceOverrideType;
import org.example.faceattendancesystem.enums.AttendanceStatus;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.AttendanceMapper;
import org.example.faceattendancesystem.repository.*;
import org.example.faceattendancesystem.service.AttendanceService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.example.faceattendancesystem.enums.LeaveType;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.temporal.ChronoUnit;
import java.util.*;

@Service
public class AttendanceServiceImpl implements AttendanceService {

    private static final Logger logger = LoggerFactory.getLogger(AttendanceServiceImpl.class);

    @Autowired
    private ShiftConfigRepository shiftConfigRepository;
    @Autowired
    private UsersRepository usersRepository;
    @Autowired
    private FaceVectorRepository faceVectorRepository;
    @Autowired
    private AttendanceLogRepository attendanceLogRepository;
    @Autowired
    private LeaveRequestRepository leaveRequestRepository;
    @Autowired
    private AttendanceOverrideRepository attendanceOverrideRepository;

    private static final double MIN_SIMILARITY_THRESHOLD = 0.62;
    private static final int EMBEDDING_SIZE = 128;
    private static final int MAX_CHECKIN_PER_DAY = 3;
    private static final double MASK_SIMILARITY_THRESHOLD = 0.45;  // Lower threshold for mask recognition

    /**
     * Chuyển đổi byte[] thành float[]
     */
    private float[] decodeVector(byte[] vectorBytes) {
        if (vectorBytes == null || vectorBytes.length != EMBEDDING_SIZE * 4) {
            logger.warn("Vector size mismatch. Expected {} bytes, got {}",
                    EMBEDDING_SIZE * 4, vectorBytes == null ? 0 : vectorBytes.length);
            return null;
        }

        float[] vector = new float[EMBEDDING_SIZE];
        ByteBuffer buffer = ByteBuffer.wrap(vectorBytes).order(ByteOrder.nativeOrder());

        for (int i = 0; i < EMBEDDING_SIZE; i++) {
            vector[i] = buffer.getFloat();
        }
        return vector;
    }

    /**
     * Tính Cosine Similarity
     */
    private double calculateCosineSimilarity(float[] vectorA, float[] vectorB) {
        if (vectorA == null || vectorB == null || vectorA.length != vectorB.length) {
            return 0.0;
        }

        double dotProduct = 0.0;
        double normA = 0.0;
        double normB = 0.0;

        for (int i = 0; i < vectorA.length; i++) {
            dotProduct += vectorA[i] * vectorB[i];
            normA += vectorA[i] * vectorA[i];
            normB += vectorB[i] * vectorB[i];
        }

        if (normA == 0.0 || normB == 0.0) {
            return 0.0;
        }

        return dotProduct / (Math.sqrt(normA) * Math.sqrt(normB));
    }

    /**
     * Xác thực khuôn mặt - HỖ TRỢ MASK
     */
    private boolean verifyFaceVector(Users user, byte[] newFaceVectorBytes) {
        float[] newVector = decodeVector(newFaceVectorBytes);
        if (newVector == null) {
            logger.warn("Invalid face vector from client");
            return false;
        }

        List<FaceVector> storedVectors = faceVectorRepository.findAllByUsers(user);
        if (storedVectors.isEmpty()) {
            logger.warn("No face vectors registered for user: {}", user.getEmployeeCode());
            return false;
        }

        double maxSimilarity = 0.0;
        String matchType = "none";

        for (FaceVector storedVector : storedVectors) {
            // Try full face match first
            float[] storedFullFace = decodeVector(storedVector.getFacevector());
            if (storedFullFace != null) {
                double fullFaceSimilarity = calculateCosineSimilarity(newVector, storedFullFace);
                if (fullFaceSimilarity > maxSimilarity) {
                    maxSimilarity = fullFaceSimilarity;
                    matchType = "full face";
                }
            }

            // Try upper face (mask) if available
            if (Boolean.TRUE.equals(storedVector.getHasMaskSupport()) && storedVector.getUpperFaceVector() != null) {
                float[] storedUpperFace = decodeVector(storedVector.getUpperFaceVector());
                // Trong verifyFaceVector() - dòng ~137
                if (storedUpperFace != null) {
                    double upperFaceSimilarity = calculateCosineSimilarity(newVector, storedUpperFace);

                    // ✅ BOOST UPPER FACE (vì chính xác hơn khi đeo mask)
                    double adjustedUpperSimilarity = upperFaceSimilarity * 1.10;  // ← Tăng từ 1.05 → 1.10

                    if (adjustedUpperSimilarity > maxSimilarity) {
                        maxSimilarity = adjustedUpperSimilarity;
                        matchType = "upper face (mask)";
                    }
                }
            }
        }

        // Use lower threshold for mask recognition
        double threshold = matchType.contains("mask") ? MASK_SIMILARITY_THRESHOLD : MIN_SIMILARITY_THRESHOLD;

        logger.info("Face verification for {}: similarity = {:.4f} (type: {}, threshold: {:.4f})",
                user.getEmployeeCode(), maxSimilarity, matchType, threshold);

        return maxSimilarity >= threshold;
    }

    /**
     * Auto-detect user từ face vector - HỖ TRỢ MASK
     */
    private Users findUserByFaceVector(byte[] inputFaceVectorBytes) {
        float[] inputVector = decodeVector(inputFaceVectorBytes);
        if (inputVector == null) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid face vector");
        }

        List<FaceVector> allVectors = faceVectorRepository.findAllWithUser();
        if (allVectors.isEmpty()) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "No registered faces in system");
        }

        double maxSimilarity = 0.0;
        Users matchedUser = null;
        String matchType = "none";

        for (FaceVector storedVector : allVectors) {
            // Try full face
            float[] storedFullFace = decodeVector(storedVector.getFacevector());
            if (storedFullFace != null) {
                double fullFaceSimilarity = calculateCosineSimilarity(inputVector, storedFullFace);

                logger.debug("Similarity check - Employee: {} | Full face: {:.4f}",
                        storedVector.getUsers().getEmployeeCode(), fullFaceSimilarity);

                if (fullFaceSimilarity > maxSimilarity) {
                    maxSimilarity = fullFaceSimilarity;
                    matchedUser = storedVector.getUsers();
                    matchType = "full face";
                }
            }

            // Try upper face (mask)
            if (Boolean.TRUE.equals(storedVector.getHasMaskSupport()) && storedVector.getUpperFaceVector() != null) {
                float[] storedUpperFace = decodeVector(storedVector.getUpperFaceVector());
                if (storedUpperFace != null) {
                    double upperFaceSimilarity = calculateCosineSimilarity(inputVector, storedUpperFace);

                    logger.debug("Similarity check - Employee: {} | Upper face (mask): {:.4f}",
                            storedVector.getUsers().getEmployeeCode(), upperFaceSimilarity);

                    if (upperFaceSimilarity > maxSimilarity) {
                        maxSimilarity = upperFaceSimilarity;
                        matchedUser = storedVector.getUsers();
                        matchType = "upper face (mask)";
                    }
                }
            }
        }

        // Use appropriate threshold
        double threshold = matchType.contains("mask") ? MASK_SIMILARITY_THRESHOLD : MIN_SIMILARITY_THRESHOLD;
        double confidencePercent = maxSimilarity * 100;

        logger.info("Auto-detect result - Max Similarity: {:.2f}% (Type: {}, Threshold: {:.2f}%)",
                confidencePercent, matchType, threshold * 100);

        if (maxSimilarity >= threshold && matchedUser != null) {
            logger.info("✓ Face matched: {} (Confidence: {}%, Type: {})",
                    matchedUser.getEmployeeCode(), (int) confidencePercent, matchType);
            return matchedUser;
        } else {
            throw new BusinessException(ErrorCode.INVALID_INPUT,
                    String.format("Employee not found. Similarity: %.2f%% (Threshold: %.2f%%)",
                            confidencePercent, threshold * 100));
        }
    }

    /**
     * Main: Process Attendance (Auto Check-in/Check-out)
     */
    @Override
    @Transactional
    public AttendanceResponseDTO processAttendance(AttendanceRequestDTO request) {
        LocalDateTime currentTime = LocalDateTime.now();
        LocalDate today = currentTime.toLocalDate();

        byte[] faceVectorBytes;
        try {
            faceVectorBytes = Base64.getDecoder().decode(request.getFaceVectorBase64());
        } catch (IllegalArgumentException e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid Base64 face vector");
        }

        Users user;

        if (request.getEmployeeCode() != null && !request.getEmployeeCode().isBlank()) {
            user = usersRepository.findByLoginId(request.getEmployeeCode())
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "Không tìm thấy nhân viên: " + request.getEmployeeCode()));

            if (!verifyFaceVector(user, faceVectorBytes)) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Xác thực khuôn mặt thất bại");
            }
        } else {
            user = findUserByFaceVector(faceVectorBytes);
        }

        List<AttendanceLog> logs = attendanceLogRepository.findByUserAndWorkDate(user, today);
        AttendanceLog todayLog = logs.isEmpty() ? null : logs.get(0);

        if (todayLog != null && Boolean.TRUE.equals(todayLog.isOverridden())) {
            logger.info("BLOCKED ATTENDANCE: {} đã được Admin sửa tay → Không cho phép quét mặt thêm!",
                    user.getEmployeeCode());
            todayLog.setUpdatedAt(currentTime);
            attendanceLogRepository.save(todayLog);
            return AttendanceMapper.toResponseDTO(todayLog);
        }

        Optional<AttendanceLog> ongoingLog = attendanceLogRepository
                .findByUserAndWorkDateAndCheckOutTimeIsNull(user, today);

        if (ongoingLog.isPresent()) {
            logger.info("Đã có log đang làm việc → Xử lý CHECK-OUT cho {}", user.getEmployeeCode());
            return processCheckOut(user, ongoingLog.get(), currentTime);
        }

        logger.info("Chưa có log hôm nay → Tạo CHECK-IN mới cho {}", user.getEmployeeCode());
        return processCheckIn(user, currentTime);
    }

    private AttendanceResponseDTO processCheckIn(Users user, LocalDateTime checkInTime) {
        LocalDate today = checkInTime.toLocalDate();
        LocalTime checkInTimeOnly = checkInTime.toLocalTime();
        LocalTime shiftStart = getShiftStartTime();

        List<AttendanceLog> adminSetLogs = attendanceLogRepository.findByUserAndWorkDate(user, today);
        if (!adminSetLogs.isEmpty()) {
            AttendanceLog adminLog = adminSetLogs.get(0);
            logger.info("ADMIN ĐÃ SET SẴN CHO {} NGÀY {} → KHÔNG GHI ĐÈ!",
                    user.getEmployeeCode(), today);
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

        boolean isLate = checkInTimeOnly.isAfter(shiftStart);
        newLog.setAttendanceStatus(isLate ? AttendanceStatus.LATE : AttendanceStatus.ON_TIME);

        logger.info("CHECK-IN {} | {} | Giờ vào: {} | Ca bắt đầu: {}",
                isLate ? "MUỘN" : "ĐÚNG GIỜ", user.getEmployeeCode(), checkInTimeOnly, shiftStart);

        AttendanceLog savedLog = attendanceLogRepository.save(newLog);

        logger.info("CHECK-IN THÀNH CÔNG | {} ({}) | Thời gian: {} | Trạng thái: {}",
                user.getEmployeeCode(), user.getFullName(), checkInTimeOnly,
                savedLog.getAttendanceStatus().getDisplayName());

        return AttendanceMapper.toResponseDTO(savedLog);
    }

    private AttendanceResponseDTO processCheckOut(Users user, AttendanceLog log, LocalDateTime checkOutTime) {
        long minutesWorked = ChronoUnit.MINUTES.between(log.getCheckInTime(), checkOutTime);
        if (minutesWorked < 10) {
            logger.info("BỎ QUA check-out nhầm – {} chỉ làm {} phút",
                    user.getEmployeeCode(), minutesWorked);
            return AttendanceMapper.toResponseDTO(log);
        }

        log.setCheckOutTime(checkOutTime);
        log.setUpdatedAt(LocalDateTime.now());

        LocalTime checkInTimeOnly = log.getCheckInTime().toLocalTime();
        LocalTime checkOutTimeOnly = checkOutTime.toLocalTime();
        LocalTime shiftEnd = getShiftEndTime();

        boolean isEarlyLeave = checkOutTimeOnly.isBefore(shiftEnd);
        boolean wasLate = checkInTimeOnly.isAfter(getShiftStartTime());

        int otMinutes = 0;
        if (checkOutTimeOnly.isAfter(shiftEnd)) {
            otMinutes = (int) ChronoUnit.MINUTES.between(shiftEnd, checkOutTimeOnly);
        }

        log.setOtMinutes(otMinutes);
        log.setTotalWorkingMinutes((int) minutesWorked);

        AttendanceStatus status;
        if (wasLate && isEarlyLeave) status = AttendanceStatus.LATE_EARLY_LEAVE;
        else if (wasLate) status = AttendanceStatus.LATE;
        else if (isEarlyLeave) status = AttendanceStatus.EARLY_LEAVE;
        else status = AttendanceStatus.FULL_TIME;

        log.setAttendanceStatus(status);
        AttendanceLog saved = attendanceLogRepository.save(log);

        logger.info("CHECK-OUT THÀNH CÔNG | {} | Làm: {} phút | Trạng thái: {}",
                user.getEmployeeCode(), minutesWorked, status.getDisplayName());

        return AttendanceMapper.toResponseDTO(saved);
    }

    @Override
    public void registerFaceVector(String employeeCode, String faceVectorBase64) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                        "Employee not found: " + employeeCode));

        List<FaceVector> existingVectors = faceVectorRepository.findAllByUsers(user);
        if (!existingVectors.isEmpty()) {
            faceVectorRepository.deleteAll(existingVectors);
            logger.info("Deleted {} old face vector(s) for user: {}",
                    existingVectors.size(), employeeCode);
        }

        byte[] faceVectorBytes;
        try {
            faceVectorBytes = Base64.getDecoder().decode(faceVectorBase64);
        } catch (IllegalArgumentException e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid Base64 face vector");
        }

        if (faceVectorBytes.length != EMBEDDING_SIZE * 4) {
            logger.error("Vector size error - Expected {} bytes, got {}",
                    EMBEDDING_SIZE * 4, faceVectorBytes.length);
            throw new BusinessException(ErrorCode.INVALID_INPUT,
                    String.format("Invalid vector size. Expected %d bytes, got %d bytes",
                            EMBEDDING_SIZE * 4, faceVectorBytes.length));
        }

        FaceVector newVector = new FaceVector();
        newVector.setUsers(user);
        newVector.setFacevector(faceVectorBytes);
        newVector.setCreated_at(LocalDateTime.now());

        faceVectorRepository.save(newVector);

        logger.info("✓ Face vector registered successfully for user: {}", employeeCode);
    }

    @Override
    @Transactional
    public void registerFaceVectorWithMask(String employeeCode, String faceVectorBase64, String upperFaceVector) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(
                        ErrorCode.USER_NOT_EXISTED,
                        "Employee not found: " + employeeCode
                ));

        byte[] vectorBytes;
        try {
            vectorBytes = Base64.getDecoder().decode(faceVectorBase64);
        } catch (Exception e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid Base64 face vector");
        }

        if (vectorBytes.length != EMBEDDING_SIZE * 4) {
            throw new BusinessException(ErrorCode.INVALID_INPUT,
                    String.format("Invalid vector size. Expected %d bytes, got %d bytes",
                            EMBEDDING_SIZE * 4, vectorBytes.length));
        }

        byte[] upperVectorBytes = null;
        boolean hasMaskSupport = false;

        if (upperFaceVector != null && !upperFaceVector.trim().isEmpty()) {
            try {
                upperVectorBytes = Base64.getDecoder().decode(upperFaceVector);
                if (upperVectorBytes.length == EMBEDDING_SIZE * 4) {
                    hasMaskSupport = true;
                    logger.info("Upper face vector validated: {} bytes", upperVectorBytes.length);
                } else {
                    logger.warn("Upper face vector has invalid size: {}, ignoring", upperVectorBytes.length);
                    upperVectorBytes = null;
                }
            } catch (Exception e) {
                logger.warn("Failed to decode upper face vector: {}", e.getMessage());
            }
        }

        List<FaceVector> existingVectors = faceVectorRepository.findAllByUsers(user);
        if (!existingVectors.isEmpty()) {
            faceVectorRepository.deleteAll(existingVectors);
            logger.info("Deleted {} old face vector(s) for user: {}",
                    existingVectors.size(), employeeCode);
        }

        FaceVector faceVector = new FaceVector();
        faceVector.setUsers(user);
        faceVector.setFacevector(vectorBytes);
        faceVector.setUpperFaceVector(upperVectorBytes);
        faceVector.setHasMaskSupport(hasMaskSupport);
        faceVector.setCreated_at(LocalDateTime.now());

        faceVectorRepository.save(faceVector);

        logger.info("✓ Face vector registered for employee: {} (mask support: {})",
                employeeCode, hasMaskSupport);
    }

    @Override
    public List<AttendanceLog> getAllAttendanceLogs() {
        return attendanceLogRepository.findAll();
    }

    @Override
    public List<AttendanceLog> getAttendanceLogsByEmployeeCode(String employeeCode) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                        "Employee not found: " + employeeCode));
        return attendanceLogRepository.findAllByUser(user);
    }

    @Override
    public boolean setGlobalShiftTime(String startTime, String endTime) {
        logger.info("=== AttendanceServiceImpl.setGlobalShiftTime ===");
        logger.info("Start time: {}", startTime);
        logger.info("End time: {}", endTime);

        try {
            LocalTime startLocalTime = LocalTime.parse(startTime);
            LocalTime endLocalTime = LocalTime.parse(endTime);

            logger.info("Parsed start time: {}", startLocalTime);
            logger.info("Parsed end time: {}", endLocalTime);

            ShiftConfig shiftConfig = shiftConfigRepository.findByShiftName("Morning")
                    .orElse(new ShiftConfig());

            logger.info("Found existing config: {}", shiftConfig.getId() != null);

            shiftConfig.setShiftName("Morning");
            shiftConfig.setStartTime(startLocalTime);
            shiftConfig.setEndTime(endLocalTime);
            shiftConfig.setUpdatedAt(LocalDateTime.now());

            if (shiftConfig.getCreatedAt() == null) {
                shiftConfig.setCreatedAt(LocalDateTime.now());
            }

            ShiftConfig saved = shiftConfigRepository.save(shiftConfig);
            logger.info("Saved shift config ID: {}", saved.getId());
            logger.info("Saved start time: {}", saved.getStartTime());
            logger.info("Saved end time: {}", saved.getEndTime());

            return true;

        } catch (Exception e) {
            logger.error("Error in setGlobalShiftTime: {}", e.getMessage(), e);
            return false;
        }
    }

    @Override
    public Map<String, String> getCurrentShiftTime() {
        try {
            Optional<ShiftConfig> shiftConfig = shiftConfigRepository.findByShiftName("Morning");

            if (shiftConfig.isPresent()) {
                ShiftConfig config = shiftConfig.get();
                return Map.of(
                        "startTime", config.getStartTime().toString(),
                        "endTime", config.getEndTime().toString(),
                        "shiftName", config.getShiftName(),
                        "updatedAt", config.getUpdatedAt().toString()
                );
            } else {
                return Map.of(
                        "startTime", "08:00",
                        "endTime", "17:00",
                        "shiftName", "Morning",
                        "updatedAt", "Default"
                );
            }

        } catch (Exception e) {
            logger.error("Error getting current shift time: {}", e.getMessage(), e);
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Failed to get shift time");
        }
    }

    @Override
    @Transactional
    public void markAttendanceByLeaveType(String employeeCode, LocalDate date, LeaveType leaveType) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElse(usersRepository.findByEmployeeCode(employeeCode)
                        .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Không tìm thấy nhân viên")));

        attendanceLogRepository.deleteByUserAndWorkDate(user, date);

        AttendanceLog log = new AttendanceLog();
        log.setUser(user);
        log.setWorkDate(date);
        log.setCreatedAt(LocalDateTime.now());
        log.setUpdatedAt(LocalDateTime.now());

        switch (leaveType) {
            case FULL_DAY, ANNUAL_LEAVE, SICK_LEAVE, EMERGENCY_LEAVE, UNPAID_LEAVE, MATERNITY_LEAVE, PATERNITY_LEAVE -> {
                log.setAttendanceStatus(AttendanceStatus.LEAVE);
                log.setCheckInTime(null);
                log.setCheckOutTime(null);
                log.setNote("Nghỉ phép: " + leaveType.getDisplayName());
            }
            case LATE_ARRIVAL -> {
                log.setAttendanceStatus(AttendanceStatus.ON_TIME);
                log.setNote("Đi muộn có phép: " + leaveType.getDisplayName());
            }
            case HALF_DAY -> {
                log.setAttendanceStatus(AttendanceStatus.ON_TIME);
                log.setNote("Nghỉ nửa ngày: " + leaveType.getDisplayName());
            }
            default -> {
                log.setAttendanceStatus(AttendanceStatus.LEAVE);
                log.setNote("Nghỉ phép: " + leaveType.getDisplayName());
            }
        }
        attendanceLogRepository.save(log);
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

        if (log.getAttendance_log_id() == null) {
            log.setUser(user);
            log.setWorkDate(date);
            log.setCreatedAt(LocalDateTime.now());
        }

        if (dto.checkInTime() != null && !dto.checkInTime().isBlank()) {
            log.setCheckInTime(LocalDateTime.of(date, LocalTime.parse(dto.checkInTime())));
        }
        if (dto.checkOutTime() != null && !dto.checkOutTime().isBlank()) {
            log.setCheckOutTime(LocalDateTime.of(date, LocalTime.parse(dto.checkOutTime())));
        }

        log.setAttendanceStatus(AttendanceStatus.valueOf(dto.status()));
        log.setNote("Admin sửa tay: " + dto.reason());
        log.setUpdatedAt(LocalDateTime.now());

        log.setOverridden(true);
        log.setOfficialCheckInTime(log.getCheckInTime());
        log.setOfficialCheckOutTime(log.getCheckOutTime());
        log.setOfficialStatus(log.getAttendanceStatus());

        AttendanceOverride override = new AttendanceOverride();
        override.setAttendanceLog(log);
        override.setOverrideType(AttendanceOverrideType.MANUAL_ENTRY);
        override.setReason(dto.reason());
        override.setAppliedBy("ADMIN");
        override.setCreatedAt(LocalDateTime.now());

        AttendanceLog savedLog = attendanceLogRepository.save(log);
        attendanceOverrideRepository.save(override);

        logger.warn("ADMIN SỬA TAY CHẤM CÔNG: {} | {} | {} | {}",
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
                        .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Không tìm thấy nhân viên")));
        attendanceLogRepository.deleteByUserAndWorkDate(user, date);
    }

    private LocalTime getShiftStartTime() {
        return shiftConfigRepository.findByShiftName("Morning")
                .map(ShiftConfig::getStartTime)
                .orElse(LocalTime.of(8, 30));
    }

    private LocalTime getShiftEndTime() {
        return shiftConfigRepository.findByShiftName("Morning")
                .map(ShiftConfig::getEndTime)
                .orElse(LocalTime.of(17, 30));
    }
}