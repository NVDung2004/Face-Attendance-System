package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.dto.AttendanceRequestDTO;
import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.FaceVector;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.AttendanceMapper;
import org.example.faceattendancesystem.repository.AttendanceLogRepository;
import org.example.faceattendancesystem.repository.FaceVectorRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.AttendanceService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.temporal.ChronoUnit;
import java.util.Base64;
import java.util.List;
import java.util.Optional;

@Service
public class AttendanceServiceImpl implements AttendanceService {

    private static final Logger logger = LoggerFactory.getLogger(AttendanceServiceImpl.class);

    @Autowired
    private UsersRepository usersRepository;
    @Autowired
    private FaceVectorRepository faceVectorRepository;
    @Autowired
    private AttendanceLogRepository attendanceLogRepository;

    // Giờ làm việc tiêu chuẩn (Có thể đọc từ cấu hình)
    private static final LocalTime SHIFT_START_TIME = LocalTime.of(8, 30);
    private static final LocalTime SHIFT_END_TIME = LocalTime.of(17, 30);
    private static final double MIN_SIMILARITY_THRESHOLD = 0.85; // Ngưỡng nhận diện khuôn mặt

    /**
     * Hàm giả lập logic so sánh vector khuôn mặt.
     * Trong thực tế, đây là hàm gọi đến một thư viện Machine Learning.
     * Trả về true nếu độ tương đồng vượt quá ngưỡng.
     */
    private boolean verifyFaceVector(Users user, byte[] newFaceVector) {

        // 1. Lấy vector đã lưu của người dùng
        List<FaceVector> storedVectors = faceVectorRepository.findAllByUsers(user);
         // Nếu chưa đăng ký khuôn mặt -> cảnh báo
        if (storedVectors.isEmpty()) {
            logger.warn("User ID: {} chưa có vector khuôn mặt được đăng ký.", user.getUserId());
            return false;
        }

        // 2. GIẢ LẬP: Nếu có vector đã lưu, luôn trả về true.
        // Trong thực tế, bạn sẽ lặp qua storedVectors và tính Cosine Similarity giữa newFaceVector và storedVector.getFaceVector().
        return true;
    }

    /**
     * Xử lý chính Check-in/Check-out
     */
    @Override
    public AttendanceResponseDTO processAttendance(AttendanceRequestDTO request) {
        // 0. Chuẩn bị dữ liệu
        LocalDateTime currentTime = LocalDateTime.now();
        LocalDate today = currentTime.toLocalDate();
        byte[] faceVectorBytes;

        try {
            // Chuyển Base64 String thành mảng byte
            faceVectorBytes = Base64.getDecoder().decode(request.getFaceVectorBase64());
        } catch (IllegalArgumentException e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Dữ liệu khuôn mặt (Base64) không hợp lệ.");
        }

        // 1. Tìm User bằng Employee Code
        Users user = usersRepository.findByLoginId(request.getEmployeeCode())
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED));

        // 2. Xác thực Khuôn mặt
        if (!verifyFaceVector(user, faceVectorBytes)) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Nhận diện khuôn mặt thất bại. Độ tương đồng quá thấp.");
        }

        // 3. Tìm bản ghi chấm công đang mở (chưa Check-out)
        Optional<AttendanceLog> ongoingLog = attendanceLogRepository.findByUserAndWorkDateAndCheckOutTimeIsNull(user, today);

        // 4. Xử lý logic IN/OUT
        if (ongoingLog.isPresent() && request.getOperationType().equals("OUT")) {
            // A. CHECK-OUT
            return processCheckOut(user, ongoingLog.get(), currentTime);

        } else if (ongoingLog.isEmpty() && request.getOperationType().equals("IN")) {
            // B. CHECK-IN
            return processCheckIn(user, currentTime);

        } else if (ongoingLog.isPresent() && request.getOperationType().equals("IN")) {
            // Lỗi: Đã check-in rồi mà vẫn cố gắng check-in lần nữa
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Hôm nay đã Check-in lúc " + ongoingLog.get().getCheckInTime().toLocalTime() + ". Vui lòng Check-out trước.");
        } else if (ongoingLog.isEmpty() && request.getOperationType().equals("OUT")) {
            // Lỗi: Chưa check-in mà cố gắng check-out
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Vui lòng Check-in trước khi Check-out.");
        }

        // Trường hợp không xác định
        throw new BusinessException(ErrorCode.INVALID_INPUT, "Thao tác không hợp lệ.");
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

        // 1. Xác định trạng thái Check-in (LATE/ON_TIME)
        LocalTime checkInTimeOnly = checkInTime.toLocalTime();
        if (checkInTimeOnly.isAfter(SHIFT_START_TIME)) {
            newLog.setAttendanceStatus("LATE");
        } else {
            newLog.setAttendanceStatus("ON_TIME");
        }

        AttendanceLog savedLog = attendanceLogRepository.save(newLog);
        logger.info("Check-in thành công cho User: {} ({}) lúc {}", user.getEmployeeCode(), user.getFullName(), checkInTimeOnly);

        AttendanceResponseDTO response = AttendanceMapper.toResponseDTO(savedLog);
        response.setMessage("Check-in thành công! Bạn " + (newLog.getAttendanceStatus().equals("LATE") ? "đã đi muộn." : "đã đi đúng giờ."));
        return response;
    }

    /**
     * Logic Check-out
     */
    private AttendanceResponseDTO processCheckOut(Users user, AttendanceLog log, LocalDateTime checkOutTime) {
        log.setCheckOutTime(checkOutTime);

        // 1. Tính toán thời gian làm việc (tổng giờ)
        long totalMinutes = ChronoUnit.MINUTES.between(log.getCheckInTime(), checkOutTime);
        double totalHours = totalMinutes / 60.0;

        // 2. Xác định trạng thái Check-out (EARLY_LEAVE/FULL_TIME)
        LocalTime checkOutTimeOnly = checkOutTime.toLocalTime();
        String status = "FULL_TIME";
        if (checkOutTimeOnly.isBefore(SHIFT_END_TIME)) {
            status = "EARLY_LEAVE";
        }

        // 3. Cập nhật trạng thái tổng thể (giữ trạng thái LATE nếu đã LATE)
        if (log.getAttendanceStatus().equals("ON_TIME")) {
            log.setAttendanceStatus(status);
        } else if (log.getAttendanceStatus().equals("LATE") && status.equals("EARLY_LEAVE")) {
            // Nếu đã LATE mà còn về sớm, ghi nhận trạng thái phức tạp
            log.setAttendanceStatus("LATE_EARLY_LEAVE");
        }

        AttendanceLog savedLog = attendanceLogRepository.save(log);
        logger.info("Check-out thành công cho User: {} ({}) lúc {}. Tổng giờ làm: {} giờ.", user.getEmployeeCode(), user.getFullName(), checkOutTimeOnly, String.format("%.2f", totalHours));

        AttendanceResponseDTO response = AttendanceMapper.toResponseDTO(savedLog);
        response.setTotalWorkingHours(totalHours);
        response.setMessage("Check-out thành công! Tổng giờ làm: " + String.format("%.2f", totalHours) + " giờ.");
        return response;
    }

    /**
     * Logic Lưu vector khuôn mặt lần đầu (sử dụng bởi Admin)
     */
    @Override
    public void registerFaceVector(String employeeCode, String faceVectorBase64) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED));

        // 1. Xóa tất cả các vector cũ (đảm bảo User chỉ có 1 vector duy nhất)
        List<FaceVector> existingVectors = faceVectorRepository.findAllByUsers(user);
        faceVectorRepository.deleteAll(existingVectors);

        // 2. Chuyển Base64 thành byte[]
        byte[] faceVectorBytes;
        try {
            faceVectorBytes = Base64.getDecoder().decode(faceVectorBase64);
        } catch (IllegalArgumentException e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Dữ liệu khuôn mặt (Base64) không hợp lệ.");
        }

        // 3. Tạo và lưu FaceVector mới
        FaceVector newVector = new FaceVector();
        newVector.setUsers(user);
        newVector.setFacevector(faceVectorBytes);
        newVector.setCreated_at(LocalDateTime.now());

        faceVectorRepository.save(newVector);
        logger.info("Đã đăng ký vector khuôn mặt thành công cho User: {}", employeeCode);
    }
    @Override
    public List<AttendanceLog> getAllAttendanceLogs() {
        return attendanceLogRepository.findAll();
    }

    @Override
    public List<AttendanceLog> getAttendanceLogsByEmployeeCode(String employeeCode) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED));

        return attendanceLogRepository.findAllByUser(user);
    }

}