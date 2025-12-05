package org.example.faceattendancesystem.service.impl;

import lombok.extern.slf4j.Slf4j;
import org.example.faceattendancesystem.dto.OtRequestCreateDTO;
import org.example.faceattendancesystem.dto.OtRequestResponseDTO;
import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.OtRequests;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.OtRequestStatus;
import org.example.faceattendancesystem.enums.Role;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.OtRequestMapper;
import org.example.faceattendancesystem.repository.OtRequestsRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.OtRequestService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

@Slf4j
@Service
public class OtRequestServiceImpl implements OtRequestService {

    @Autowired
    private OtRequestsRepository otRequestsRepository;

    @Autowired
    private UsersRepository usersRepository;

    private Users findUserByLoginId(String loginId) {
        return usersRepository.findByLoginId(loginId)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                        "Không tìm thấy người dùng: " + loginId));
    }

    // 1. Nhân viên tạo yêu cầu OT
    @jakarta.transaction.Transactional
    public OtRequestResponseDTO createRequest(String requesterLoginId, OtRequestCreateDTO dto) {
        Users requester = findUserByLoginId(requesterLoginId);

        // TỰ ĐỘNG GÁN ADMIN DUY NHẤT LÀM NGƯỜI DUYỆT
        Users admin = usersRepository.findByRole(Role.ADMIN)
                .stream()
                .findFirst()
                .orElseThrow(() -> new BusinessException(ErrorCode.NOT_FOUND, "Chưa có Admin trong hệ thống!"));

        OtRequests entity = new OtRequests();
        entity.setUser(requester);
        entity.setApprover(admin);                    // ← GÁN LUÔN ADMIN
        entity.setRequestDate(dto.getRequestDate());
        entity.setRequestHours(dto.getRequestHours());
        entity.setReason(dto.getReason());
        entity.setStatus(OtRequestStatus.PENDING);
        entity.setCreatedAt(LocalDateTime.now());
        entity.setType(dto.getType());
        OtRequests saved = otRequestsRepository.save(entity);
        log.info("Nhân viên {} đã gửi yêu cầu OT → duyệt bởi Admin {}",
                requester.getFullName(), admin.getFullName());

        return OtRequestMapper.toResponseDTO(saved);
    }

    // 2. Nhân viên xem danh sách OT của mình
    @Override
    public List<OtRequestResponseDTO> getRequestsByRequester(String requesterLoginId) {
        Users requester = findUserByLoginId(requesterLoginId);
        return otRequestsRepository.findAllByUserOrderByCreatedAtDesc(requester)
                .stream()
                .map(OtRequestMapper::toResponseDTO)
                .collect(Collectors.toList());
    }

    // 3. Admin / Lead duyệt hoặc từ chối yêu cầu
    @Override
    @Transactional
    public OtRequestResponseDTO updateRequestStatus(
            Long requestId,
            String approverLoginId,
            String newStatus,
            String adminNote) {

        OtRequests request = otRequestsRepository.findById(requestId)
                .orElseThrow(() -> new BusinessException(ErrorCode.NOT_FOUND,
                        "Không tìm thấy yêu cầu OT ID: " + requestId));

        Users approver = findUserByLoginId(approverLoginId);

        // CHO PHÉP ADMIN ĐƯỢC DUYỆT/TỪ CHỐI THOẢI MÁI – KHÔNG GIỚI HẠN LẦN NÀO!
        if (approver.getRole() != Role.ADMIN) {
            // Chỉ Lead/Manager mới bị giới hạn (nếu bạn có phân quyền Lead duyệt thay)
            if (!request.getApprover().getUserId().equals(approver.getUserId())) {
                throw new BusinessException(ErrorCode.UNAUTHORIZED,
                        "Bạn không có quyền xử lý yêu cầu này!");
            }
        }
        // → ADMIN THÌ ĐƯỢC LÀM GÌ CŨNG ĐƯỢC, KHÔNG CẦN KIỂM TRA TRẠNG THÁI CŨ!

        // XÓA HOÀN TOÀN ĐOẠN KIỂM TRA "ĐÃ XỬ LÝ RỒI KHÔNG CHO ĐỔI"
        // → Không còn dòng này nữa:
        // if (request.getStatus() != OtRequestStatus.PENDING && request.getProcessedAt() != null) { ... }

        // Validate trạng thái mới
        OtRequestStatus status;
        try {
            status = OtRequestStatus.valueOf(newStatus.toUpperCase());
        } catch (IllegalArgumentException e) {
            throw new BusinessException(ErrorCode.BAD_REQUEST,
                    "Trạng thái không hợp lệ: " + newStatus + ". Chỉ chấp nhận APPROVED hoặc REJECTED");
        }

        if (status != OtRequestStatus.APPROVED && status != OtRequestStatus.REJECTED) {
            throw new BusinessException(ErrorCode.BAD_REQUEST,
                    "Chỉ được phép APPROVED hoặc REJECTED");
        }

        // CẬP NHẬT THOẢI MÁI – MỖI LẦN ĐỔI ĐỀU GHI LẠI THỜI GIAN + NGƯỜI XỬ LÝ MỚI
        request.setStatus(status);
        request.setProcessedAt(LocalDateTime.now());        // Cập nhật lại thời gian
        request.setProcessedBy(approver);                   // Cập nhật lại người xử lý

        // Ghi chú: nối thêm để giữ lịch sử
        if (StringUtils.hasText(adminNote)) {
            String note = adminNote.trim();
            if (StringUtils.hasText(request.getAdminNote())) {
                note = request.getAdminNote() + " | " + note;
            }
            request.setAdminNote(note);
        }

        OtRequests updated = otRequestsRepository.save(request);

        log.info("Yêu cầu OT ID {} đã được {} bởi {} ({}) - LẦN MỚI NHẤT",
                requestId, status, approver.getFullName(), approver.getRole());

        return OtRequestMapper.toResponseDTO(updated);
    }

    // 4. Admin xem tất cả yêu cầu (có lọc theo trạng thái)
    @Override
    public List<OtRequestResponseDTO> getAllRequests(String status) {
        List<OtRequests> list;

        if (StringUtils.hasText(status)) {
            try {
                OtRequestStatus st = OtRequestStatus.valueOf(status.toUpperCase());
                list = otRequestsRepository.findAllByStatusOrderByCreatedAtDesc(st);
            } catch (IllegalArgumentException e) {
                throw new BusinessException(ErrorCode.BAD_REQUEST, "Trạng thái không hợp lệ: " + status);
            }
        } else {
            list = otRequestsRepository.findAllByOrderByCreatedAtDesc(); // nếu bạn thêm method này trong repo
        }

        return list.stream()
                .map(OtRequestMapper::toResponseDTO)
                .collect(Collectors.toList());
    }

    // 5. Lấy chi tiết 1 yêu cầu
    @Override
    public Optional<OtRequestResponseDTO> getRequestById(Long requestId) {
        return otRequestsRepository.findById(requestId)
                .map(OtRequestMapper::toResponseDTO);
    }
    @Override
    @Transactional
    public void hardDeleteOtRequest(Long requestId, String adminLoginId) {
        OtRequests request = otRequestsRepository.findById(requestId)
                .orElseThrow(() -> new BusinessException(ErrorCode.NOT_FOUND,
                        "Không tìm thấy yêu cầu OT ID: " + requestId));

        Users admin = findUserByLoginId(adminLoginId);

        if (admin.getRole() != Role.ADMIN) {
            throw new BusinessException(ErrorCode.UNAUTHORIZED,
                    "Chỉ Admin mới được xóa vĩnh viễn yêu cầu OT!");
        }

        otRequestsRepository.delete(request);

        log.warn("HARD DELETE - ADMIN {} ĐÃ XÓA VĨNH VIỄN YÊU CẦU OT ID: {} - Người gửi: {} - Lý do: {}",
                admin.getFullName(), requestId, request.getUser().getFullName(), request.getReason());
    }

    @Override
    @Transactional
    public void softDeleteOtRequest(Long requestId, String currentUserLoginId) {
        OtRequests request = otRequestsRepository.findById(requestId)
                .orElseThrow(() -> new BusinessException(ErrorCode.NOT_FOUND,
                        "Không tìm thấy yêu cầu OT ID: " + requestId));

        Users currentUser = findUserByLoginId(currentUserLoginId);

        // Chỉ cho Admin HOẶC người được gán làm approver (Lead team) mới được ẩn
        boolean canDelete = currentUser.getRole() == Role.ADMIN ||
                request.getApprover().getUserId().equals(currentUser.getUserId());

        if (!canDelete) {
            throw new BusinessException(ErrorCode.UNAUTHORIZED,
                    "Bạn không có quyền ẩn yêu cầu này!");
        }

        if (Boolean.TRUE.equals(request.getDeleted())) {
            throw new BusinessException(ErrorCode.BAD_REQUEST, "Yêu cầu đã bị ẩn trước đó!");
        }

        request.setDeleted(true);
        request.setDeletedAt(LocalDateTime.now());
        request.setDeletedBy(currentUser.getEmployeeCode());

        otRequestsRepository.save(request);

        log.info("SOFT DELETE - {} ({}) ĐÃ ẨN YÊU CẦU OT ID: {} - Lý do: {}",
                currentUser.getFullName(), currentUser.getRole(), requestId, request.getReason());
    }
}