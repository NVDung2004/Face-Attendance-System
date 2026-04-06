package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.dto.OtRegistrationDTO;
import org.example.faceattendancesystem.dto.OtRequestDTO; // Cần tạo DTO này
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.OtRequest;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.OtApprovalStatus;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.AttendanceMapper;
import org.example.faceattendancesystem.mapper.OtRequestMapper;
import org.example.faceattendancesystem.repository.AttendanceLogRepository;
import org.example.faceattendancesystem.repository.OtRequestRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.OvertimeService;
import org.example.faceattendancesystem.service.ShiftConfigService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.time.format.DateTimeParseException;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;


@Service
public class OvertimeServiceImpl implements OvertimeService {

    @Autowired
    private OtRequestRepository otRequestRepository;

    @Autowired
    private UsersRepository usersRepository;

    @Autowired
    private ShiftConfigService shiftConfigService;

    @Autowired
    private AttendanceLogRepository attendanceLogRepository;

    // Giả định AttendanceMapper là static utility

    @Override
    @Transactional
    public String createOtRequest(OtRegistrationDTO request, String principal) {
        // 1. Tìm User
        Users user = usersRepository.findByLoginId(principal)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "User not found or principal invalid."));

        // 2. Chuyển đổi ngày
        LocalDate requestDate;
        try {
            requestDate = LocalDate.parse(request.getDate());
        } catch (DateTimeParseException e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid date format. Use YYYY-MM-DD.");
        }

        //  FIX #8: Kiểm tra user đã check-out hay chưa
        List<AttendanceLog> existingLogs = attendanceLogRepository.findByUserAndWorkDate(user, requestDate);
        if (!existingLogs.isEmpty()) {
            AttendanceLog log = existingLogs.get(0);
            if (log.getCheckOutTime() != null) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, 
                    "Cannot request OT after checkout. OT must be requested during work time.");
            }
        }

        // 3. Cho phép gửi nhiều đơn OT/ngày, nhưng nếu đã có đơn APPROVED hoặc PENDING thì chặn gửi mới
        List<OtRequest> existingOts = otRequestRepository.findAllByUserAndRequestDate(user, requestDate);
        boolean hasApproved = existingOts.stream().anyMatch(ot -> ot.getStatus() == OtApprovalStatus.APPROVED);
        if (hasApproved) {
            throw new BusinessException(ErrorCode.OT_REQUEST_CONFLICT, "An OT request for this date has already been approved.");
        }
        
        //  FIX #9: Only allow one PENDING request per day
        boolean hasPending = existingOts.stream().anyMatch(ot -> ot.getStatus() == OtApprovalStatus.PENDING);
        if (hasPending) {
            throw new BusinessException(ErrorCode.OT_REQUEST_CONFLICT, 
                "An OT request for this date is still pending. Please wait for admin approval or rejection before requesting again.");
        }

        // 4. Tạo Entity OtRequest và lưu
        OtRequest otRequest = new OtRequest();
        otRequest.setUser(user);
        otRequest.setRequestDate(requestDate);
        otRequest.setHoursRequested(request.getHours());
        otRequest.setReason(request.getReason());
        otRequest.setStatus(OtApprovalStatus.PENDING);

        otRequestRepository.save(otRequest);

        // =================================================================
        // 🔥 NOTE: Do NOT sync here anymore (Fix #9)
        // =================================================================
        // Lý do: AttendanceLog.otApprovalStatus được set khi user checkout
        // Nếu sync ở đây, multiple OT requests sẽ ghi đè nhau
        // Sync chỉ nên xảy ra khi Admin approve/reject request
        // =================================================================

        return String.format(" Yêu cầu OT %.1f giờ vào ngày %s đã được gửi thành công. Vui lòng chờ Admin duyệt.",
                request.getHours(), request.getDate());
    }
    // =========================================================================
    // HÀM OT LOCK (GIỮ NGUYÊN)
    // =========================================================================

    @Override
    public LocalTime getApprovedOtEndTime(Users user, LocalDate date) {
        // Lấy tất cả đơn OT của user cho ngày đó
        List<OtRequest> otList = otRequestRepository.findAllByUserAndRequestDate(user, date);
        // Lấy đơn OT đã được duyệt (APPROVED) mới nhất (nếu có)
        OtRequest approvedOt = otList.stream()
                .filter(ot -> ot.getStatus() == OtApprovalStatus.APPROVED)
                .findFirst()
                .orElse(null);
        if (approvedOt != null) {
            LocalTime shiftEnd = shiftConfigService.getShiftEndTime();
            double requestedHours = approvedOt.getHoursRequested();
            long requestedMinutes = (long) (requestedHours * 60);
            return shiftEnd.plusMinutes(requestedMinutes);
        }
        return null;
    }

    @Override
    @Transactional(readOnly = true)
    public List<OtRequestDTO> getPendingOtRequests(LocalDate date) {

        // Nếu Client truyền ngày, chúng ta chỉ lấy Requests của ngày đó (bất kể status)
        if (date != null) {
            // Sử dụng hàm Repository mới: findByRequestDate
            List<OtRequest> requests = otRequestRepository.findByRequestDate(date);
            return requests.stream().map(OtRequestMapper::toDTO).collect(Collectors.toList());
        } else {
            // Nếu Client không truyền ngày (get_pending_ot() gọi không tham số)
            // Đây là cách tối ưu nhất: Lấy tất cả, sắp xếp theo ngày/giờ tạo
            List<OtRequest> requests = otRequestRepository.findAllByOrderByRequestDateDescCreatedAtDesc();
            return requests.stream().map(OtRequestMapper::toDTO).collect(Collectors.toList());
        }
    }

    // =========================================================================
    // HÀM ADMIN PUT (DUYỆT ĐƠN)
    // =========================================================================
    // File: OvertimeServiceImpl.java (THAY THẾ HÀM CŨ reviewOtLog)

    @Override
    @Transactional
    public String reviewOtRequest(Long requestId, String status, String reviewNote, String principal) {
        // Lấy thông tin Admin đang duyệt
        Users approver = usersRepository.findByLoginId(principal)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Approver not found"));

        // 1. Tìm OtRequest
        OtRequest otRequest = otRequestRepository.findById(requestId)
                .orElseThrow(() -> new BusinessException(ErrorCode.INVALID_INPUT, "OT Request not found with ID: " + requestId));

        // 2. KIỂM TRA TRẠNG THÁI (FIX LOGIC RE-REVIEW)
        if (otRequest.getStatus() == OtApprovalStatus.CANCELED) { throw new BusinessException(ErrorCode.INVALID_ACTION, "Canceled OT requests cannot be reviewed or re-reviewed."); }
        // Bỏ qua kiểm tra PENDING, cho phép duyệt APPROVED/REJECTED

        // 3. Chuyển đổi status
        OtApprovalStatus approvalStatus;
        try {
            approvalStatus = OtApprovalStatus.valueOf(status.toUpperCase());
        } catch (IllegalArgumentException e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid status: " + status);
        }

        // 4. CẬP NHẬT OtRequest
        otRequest.setStatus(approvalStatus);
        otRequest.setReviewNote(reviewNote);
        otRequest.setApprover(approver);
        otRequest.setReviewedAt(LocalDateTime.now());
        otRequestRepository.save(otRequest);

        // 5. TÌM VÀ ĐỒNG BỘ AttendanceLog tương ứng (BẮT BUỘC)
        List<AttendanceLog> logs = attendanceLogRepository.findByUserAndWorkDate(otRequest.getUser(), otRequest.getRequestDate());
        if (!logs.isEmpty()) {
            AttendanceLog log = logs.get(0);
            log.setOtApprovalStatus(approvalStatus);
            log.setOtReviewNote(reviewNote);
            if (approvalStatus == OtApprovalStatus.APPROVED) {
                // Lấy thời gian check-out và shift end
                LocalDateTime checkOut = log.getCheckOutTime();
                LocalTime shiftEnd = shiftConfigService.getShiftEndTime();
                LocalDateTime shiftEndDateTime = log.getWorkDate().atTime(shiftEnd);
                int actualOtMinutes = 0;
                if (checkOut != null && checkOut.isAfter(shiftEndDateTime)) {
                    actualOtMinutes = (int) java.time.Duration.between(shiftEndDateTime, checkOut).toMinutes();
                }
                int requestedOtMinutes = (int) (otRequest.getHoursRequested() * 60);
                int otMinutes = Math.min(actualOtMinutes, requestedOtMinutes);
                otMinutes = Math.max(otMinutes, 0); // Không âm
                log.setOtMinutes(otMinutes);
            } else if (approvalStatus == OtApprovalStatus.REJECTED || approvalStatus == OtApprovalStatus.CANCELED) {
                log.setOtMinutes(0);
            }
            attendanceLogRepository.save(log);
        }

        return String.format(" Yêu cầu OT ID %d của %s đã được duyệt lại thành công. Status: %s",
                requestId, otRequest.getUser().getFullName(), approvalStatus.name());
    }


    // =========================================================================
    // HÀM EMPLOYEE GET (LỊCH SỬ)
    // =========================================================================
    @Override
    @Transactional(readOnly = true)
    public List<OtRequestDTO> getMyOtRequests(String principal) {
        // 1. Tìm User
        Users user = usersRepository.findByLoginId(principal)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "User not found."));

        // 2. Lấy tất cả OtRequest của User này
        List<OtRequest> requests = otRequestRepository.findAllByUserOrderByRequestDateDesc(user);

        // 3. Map sang DTO
        return requests.stream()
                .map(OtRequestMapper::toDTO)
                .collect(Collectors.toList());
    }
    // Trong OvertimeServiceImpl.java

    @Override
    @Transactional
    public String cancelOtRequest(Long requestId, String principal) {
        // 1. Tìm User
        Users user = usersRepository.findByLoginId(principal)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "User not found."));

        // 2. Tìm OtRequest
        OtRequest request = otRequestRepository.findById(requestId)
                .orElseThrow(() -> new BusinessException(ErrorCode.INVALID_INPUT, "OT Request not found"));

        // 3. Kiểm tra quyền sở hữu
        if (!request.getUser().equals(user)) {
            throw new BusinessException(ErrorCode.OT_REQUEST_CONFLICT, "You can only cancel your own OT requests.");
        }
        if (request.getStatus() != OtApprovalStatus.PENDING) {
            // FIX: Đảm bảo message lỗi này là business exception để Controller format lại thành JSON.
            throw new BusinessException(ErrorCode.INVALID_ACTION,
                    String.format("Cannot cancel request. Status is currently %s (Only PENDING can be canceled).", request.getStatus().name()));
        }

        // 5. Cập nhật trạng thái OtRequest
        request.setStatus(OtApprovalStatus.CANCELED);
        otRequestRepository.save(request);

        // 6. Cập nhật AttendanceLog (Nếu Log đã tồn tại và đang là PENDING OT)
        List<AttendanceLog> logs = attendanceLogRepository.findByUserAndWorkDate(user, request.getRequestDate());
        if (!logs.isEmpty()) {
            // Lấy log chấm công đầu tiên cho ngày đó (giả định là log duy nhất cần cập nhật)
            AttendanceLog log = logs.get(0);

            // Chỉ cập nhật nếu trạng thái OT đang chờ duyệt
            if (log.getOtApprovalStatus() == OtApprovalStatus.PENDING) {
                log.setOtApprovalStatus(OtApprovalStatus.CANCELED);
                log.setOtMinutes(0);
                attendanceLogRepository.save(log);
            }
        }

        return String.format(" Yêu cầu OT ID %d đã được hủy thành công.", requestId);
    }
    @Override
    @Transactional(readOnly = true)
    public double getRequestedOtHours(Users user, LocalDate date) {
        // Lấy tổng số giờ của tất cả đơn OT PENDING hoặc APPROVED trong ngày
        List<OtRequest> otList = otRequestRepository.findAllByUserAndRequestDate(user, date);
        return otList.stream()
                .filter(ot -> ot.getStatus() == OtApprovalStatus.PENDING || ot.getStatus() == OtApprovalStatus.APPROVED)
                .mapToDouble(OtRequest::getHoursRequested)
                .sum();
    }
    @Override
    @Transactional(readOnly = true)
    public boolean hasPendingOtRequest(Users user, LocalDate date) {
        // Sử dụng Repository để kiểm tra sự tồn tại của đơn PENDING
        return otRequestRepository.existsByUserAndRequestDateAndStatus(
                user, date, OtApprovalStatus.PENDING);
    }
}