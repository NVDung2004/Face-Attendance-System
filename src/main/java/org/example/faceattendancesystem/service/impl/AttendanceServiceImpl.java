package org.example.faceattendancesystem.service.impl;

import jakarta.transaction.Transactional;
import org.example.faceattendancesystem.dto.AttendanceRequestDTO;
import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.FaceVector;
import org.example.faceattendancesystem.entity.ShiftConfig;
import org.example.faceattendancesystem.entity.Users;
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
import org.example.faceattendancesystem.enums.LeaveStatus;  // ✅ Thêm
import org.example.faceattendancesystem.enums.LeaveType;    // ✅ Thêm
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.temporal.ChronoUnit;
import java.util.Base64;
import java.util.List;
import java.util.Map;
import java.util.Optional;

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

    private static final double MIN_SIMILARITY_THRESHOLD = 0.62;
    private static final int EMBEDDING_SIZE = 128;
    private static final int MAX_CHECKIN_PER_DAY = 3;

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
     * Xác thực khuôn mặt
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
        for (FaceVector storedVector : storedVectors) {
            float[] storedVectorFloat = decodeVector(storedVector.getFacevector());
            if (storedVectorFloat == null) continue;

            double similarity = calculateCosineSimilarity(newVector, storedVectorFloat);
            maxSimilarity = Math.max(maxSimilarity, similarity);
        }

        logger.info("Face verification for {}: similarity = {}",
                user.getEmployeeCode(), String.format("%.4f", maxSimilarity));

        return maxSimilarity >= MIN_SIMILARITY_THRESHOLD;
    }

    /**
     * Auto-detect user từ face vector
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

        for (FaceVector storedVector : allVectors) {
            float[] storedVectorFloat = decodeVector(storedVector.getFacevector());
            if (storedVectorFloat == null) continue;

            double similarity = calculateCosineSimilarity(inputVector, storedVectorFloat);

            logger.debug("Similarity check - Employee: {} | Score: {}",
                    storedVector.getUsers().getEmployeeCode(),
                    String.format("%.4f", similarity));

            if (similarity > maxSimilarity) {
                maxSimilarity = similarity;
                matchedUser = storedVector.getUsers();
            }
        }

        double confidencePercent = maxSimilarity * 100;
        logger.info("Auto-detect result - Max Similarity: {} (Threshold: {})",
                String.format("%.2f%%", confidencePercent),
                String.format("%.2f%%", MIN_SIMILARITY_THRESHOLD * 100));

        if (maxSimilarity >= MIN_SIMILARITY_THRESHOLD && matchedUser != null) {
            logger.info("✓ Face matched: {} (Confidence: {}%)",
                    matchedUser.getEmployeeCode(), (int) confidencePercent);
            return matchedUser;
        } else {
            throw new BusinessException(ErrorCode.INVALID_INPUT,
                    String.format("Employee not found. Similarity: %.2f%% (Threshold: %.2f%%)",
                            confidencePercent, MIN_SIMILARITY_THRESHOLD * 100));
        }
    }

    /**
     * Main: Process Attendance (Auto Check-in/Check-out)
     */
    @Override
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

        // Mode 1: Manual employee code
        if (request.getEmployeeCode() != null && !request.getEmployeeCode().isEmpty()) {
            logger.info("Mode 1: Manual employee code: {}", request.getEmployeeCode());

            user = usersRepository.findByLoginId(request.getEmployeeCode())
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "Employee not found: " + request.getEmployeeCode()));

            if (!verifyFaceVector(user, faceVectorBytes)) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Face verification failed");
            }
        }
        // Mode 2: Auto-detect from face
        else {
            logger.info("Mode 2: Auto-detect from face vector");
            user = findUserByFaceVector(faceVectorBytes);
        }

        // ✅ CHECK: Có log admin set hôm nay chưa?
        List<AttendanceLog> existingLogs = attendanceLogRepository
                .findByUserAndWorkDate(user, today);

        if (!existingLogs.isEmpty()) {
            AttendanceLog log = existingLogs.get(0);
            logger.info("✓ Found admin-set log for {}", user.getEmployeeCode());

            // ✅ Nếu chưa checkout → đây là CHECK-OUT
            if (log.getCheckOutTime() == null) {
                logger.info("✓ Ongoing log found, processing CHECK-OUT");
                return processCheckOut(user, log, currentTime);
            }
            // ✅ Nếu đã checkout → dùng lại log này (không tạo mới)
            else {
                logger.info("✓ Already checked out. Admin-set log status: {}", log.getAttendanceStatus());
                // ✅ Trả về log cũ (admin-set status)
                return AttendanceMapper.toResponseDTO(log);
            }
        }

        // ✅ Không có log admin → Tìm ongoing log (auto check-in trước đó)
        Optional<AttendanceLog> ongoingLog = attendanceLogRepository
                .findByUserAndWorkDateAndCheckOutTimeIsNull(user, today);

        if (ongoingLog.isPresent()) {
            logger.info("Found ongoing check-in → Processing CHECK-OUT");
            return processCheckOut(user, ongoingLog.get(), currentTime);
        } else {
            logger.info("No ongoing check-in → Processing new CHECK-IN");

            // Check limit
            List<AttendanceLog> todayLogs = attendanceLogRepository
                    .findByUserAndWorkDate(user, today);

            if (todayLogs.size() >= MAX_CHECKIN_PER_DAY) {
                throw new BusinessException(ErrorCode.INVALID_INPUT,
                        String.format("Maximum check-in limit (%d) exceeded for today", MAX_CHECKIN_PER_DAY));
            }

            return processCheckIn(user, currentTime);
        }
    }

    /**
     * Logic Check-in
     */
    private AttendanceResponseDTO processCheckIn(Users user, LocalDateTime checkInTime) {
        AttendanceLog newLog = new AttendanceLog();
        newLog.setUser(user);
        newLog.setWorkDate(checkInTime.toLocalDate());
        newLog.setCheckInTime(checkInTime);
        newLog.setCreatedAt(LocalDateTime.now());
        newLog.setUpdatedAt(LocalDateTime.now());

        LocalTime checkInTimeOnly = checkInTime.toLocalTime();
        LocalTime shiftStart = getShiftStartTime();

        if (checkInTimeOnly.isAfter(shiftStart)) {
            newLog.setAttendanceStatus(AttendanceStatus.LATE);
        } else {
            newLog.setAttendanceStatus(AttendanceStatus.ON_TIME);
        }

        AttendanceLog savedLog = attendanceLogRepository.save(newLog);
        logger.info("✓ Check-in successful - User: {} ({}) at {}",
                user.getEmployeeCode(), user.getFullName(), checkInTimeOnly);

        return AttendanceMapper.toResponseDTO(savedLog);
    }

    /**
     * Logic Check-out
     */
    private AttendanceResponseDTO processCheckOut(Users user, AttendanceLog log, LocalDateTime checkOutTime) {
        log.setCheckOutTime(checkOutTime);

        long totalMinutes = ChronoUnit.MINUTES.between(log.getCheckInTime(), checkOutTime);
        double totalHours = totalMinutes / 60.0;

        LocalTime checkOutTimeOnly = checkOutTime.toLocalTime();
        LocalTime shiftEndTime = getShiftEndTime();

        // ✅ Update status based on check-out time
        String checkOutStatus = checkOutTimeOnly.isBefore(shiftEndTime) ? "EARLY_LEAVE" : "FULL_TIME";

        String currentStatus = log.getAttendanceStatus().toString();
        if ("ON_TIME".equals(currentStatus)) {
            log.setAttendanceStatus(AttendanceStatus.valueOf(checkOutStatus));
        } else if ("LATE".equals(currentStatus) && "EARLY_LEAVE".equals(checkOutStatus)) {
            log.setAttendanceStatus(AttendanceStatus.LATE_EARLY_LEAVE);
        }

        log.setUpdatedAt(LocalDateTime.now());
        AttendanceLog savedLog = attendanceLogRepository.save(log);

        logger.info("✓ Check-out successful - User: {} ({}) at {} | Total hours: {} | Status: {}",
                user.getEmployeeCode(), user.getFullName(), checkOutTimeOnly,
                String.format("%.2f", totalHours), log.getAttendanceStatus());

        return AttendanceMapper.toResponseDTO(savedLog);
    }

    /**
     * Register face vector
     */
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
    /**
     * Set global shift time
     */
    @Override
    public boolean setGlobalShiftTime(String startTime, String endTime) {
        logger.info("=== AttendanceServiceImpl.setGlobalShiftTime ===");
        logger.info("Start time: {}", startTime);
        logger.info("End time: {}", endTime);

        try {
            // Parse time strings to validate format
            LocalTime startLocalTime = LocalTime.parse(startTime);
            LocalTime endLocalTime = LocalTime.parse(endTime);

            logger.info("Parsed start time: {}", startLocalTime);
            logger.info("Parsed end time: {}", endLocalTime);

            // Find existing shift config or create new
            ShiftConfig shiftConfig = shiftConfigRepository.findByShiftName("Morning")
                    .orElse(new ShiftConfig());

            logger.info("Found existing config: {}", shiftConfig.getId() != null);

            // Set values
            shiftConfig.setShiftName("Morning"); // Ensure shift name is set
            shiftConfig.setStartTime(startLocalTime);
            shiftConfig.setEndTime(endLocalTime);
            shiftConfig.setUpdatedAt(LocalDateTime.now());

            if (shiftConfig.getCreatedAt() == null) {
                shiftConfig.setCreatedAt(LocalDateTime.now());
            }

            // Save to database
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

    /**
     * Get current shift time
     */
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
                // Return default values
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
    public void markAsLeave(String employeeCode, LocalDate leaveDate) {
        logger.info("markAsLeave called for employee: {} on date: {}", employeeCode, leaveDate);

        Users user = usersRepository.findByEmployeeCode(employeeCode)
                .orElse(usersRepository.findByLoginId(employeeCode)
                        .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                                "Không tìm thấy nhân viên: " + employeeCode)));

        // Kiểm tra đã có log hôm đó chưa
        Optional<AttendanceLog> existingLog = attendanceLogRepository
                .findByUserAndWorkDate(user, leaveDate)
                .stream()
                .findFirst();

        if (existingLog.isPresent()) {
            AttendanceLog log = existingLog.get();
            if (log.getAttendanceStatus() == AttendanceStatus.LEAVE) {
                logger.info("Đã được đánh dấu nghỉ phép trước đó. Bỏ qua.");
                return;
            }

            // Nếu đã có log (ví dụ: đã check-in rồi mới được duyệt nghỉ)
            log.setAttendanceStatus(AttendanceStatus.LEAVE);
            log.setCheckInTime(null);
            log.setCheckOutTime(null);
            log.setUpdatedAt(LocalDateTime.now());
            attendanceLogRepository.save(log);

            logger.info("Cập nhật log hiện có → trạng thái: LEAVE cho {}", employeeCode);
        } else {
            // Tạo mới log với trạng thái LEAVE
            AttendanceLog leaveLog = new AttendanceLog();
            leaveLog.setUser(user);
            leaveLog.setWorkDate(leaveDate);
            leaveLog.setAttendanceStatus(AttendanceStatus.LEAVE);
            leaveLog.setCreatedAt(LocalDateTime.now());
            leaveLog.setUpdatedAt(LocalDateTime.now());

            attendanceLogRepository.save(leaveLog);
            logger.info("Tạo mới log nghỉ phép cho {} ngày {}", employeeCode, leaveDate);
        }
    }
    /**
     * Get shift times from database
     */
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