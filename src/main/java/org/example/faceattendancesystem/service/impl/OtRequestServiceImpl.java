package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.dto.OtRequestCreateDTO;
import org.example.faceattendancesystem.dto.OtRequestResponseDTO;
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
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

@Service
public class OtRequestServiceImpl implements OtRequestService {

    private static final Logger logger = LoggerFactory.getLogger(OtRequestServiceImpl.class);


    @Autowired
    private OtRequestsRepository otRequestsRepository;

    @Autowired
    private UsersRepository usersRepository; // Cần để tìm Requester và Approver

    /**
     * Phương thức tìm kiếm Users theo Employee Code/ID/Email (dùng chung).
     */
    private Users findUserByLoginId(String loginId) {
        logger.info("Searching user by loginId: '{}'", loginId);
        return
        usersRepository.findByLoginId(loginId)
                .orElseThrow(() -> {
                    logger.warn("User not found for loginId '{}'", loginId);
                    return new BusinessException(ErrorCode.USER_NOT_EXISTED);
                });
    }




    // --- 1. CHỨC NĂNG NHÂN VIÊN: TẠO YÊU CẦU OT ---
    // Trong OtRequestServiceImpl.java

    @Override
    public OtRequestResponseDTO createRequest(String requesterLoginId, OtRequestCreateDTO request) {

        // 1. TÌM NGƯỜI YÊU CẦU (Requester) - Được đảm bảo tồn tại từ JWT
        Users requester = findUserByLoginId(requesterLoginId);
        System.out.println(requester.getEmail());
        // 2. TÌM NGƯỜI PHÊ DUYỆT (Approver) - KIỂM TRA TỒN TẠI VÀ ROLE
        Users approver;
        String approverIdentifier = request.getApproverEmail();
        logger.info("Attempting to find Approver: {}", approverIdentifier);

        try {
            // Tìm Approver bằng định danh (Email/EmployeeCode)
            // Hàm này sẽ ném BusinessException nếu không tìm thấy
            approver = usersRepository.findByEmail(approverIdentifier)
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Người phê duyệt không tồn tại trong hệ thống."));
        } catch (BusinessException e) {
            // Bắt lỗi User not found và trả về thông báo lỗi rõ ràng
            throw new BusinessException(ErrorCode.USER_NOT_EXISTED, "Người phê duyệt không tồn tại trong hệ thống.");
        }

        // 3. KIỂM TRA LOGIC VỀ VAI TRÒ VÀ ĐỐI TƯỢNG

        // KIỂM TRA A: Requester không được tự phê duyệt
        if (requester.getUserId().equals(approver.getUserId())) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Không được tự phê duyệt yêu cầu OT của chính mình.");
        }

        // KIỂM TRA B: Chỉ chấp nhận Role Admin
        if (approver.getRole() != Role.ADMIN) {
            logger.warn("OT Request rejected: Approver {} is not an authorized ADMIN.", approver.getEmployeeCode());
            throw new BusinessException(ErrorCode.UNAUTHORIZED, "Người phê duyệt phải là tài khoản Admin hoặc Quản lý.");
        }


        // 4. Tạo Entity OtRequests mới
        OtRequests otRequest = new OtRequests();
        otRequest.setUser(requester);
        otRequest.setApprover(approver);
        otRequest.setRequest_date(request.getRequestDate());
        otRequest.setRequest_hours(request.getRequestHours());
        otRequest.setStatus(OtRequestStatus.PENDING); // Sử dụng Enum
        otRequest.setCreated_at(LocalDateTime.now());

         otRequest.setReason(request.getReason()); // Giả sử Entity có trường reason

        // 5. Lưu vào DB
        OtRequests savedRequest = otRequestsRepository.save(otRequest);
        logger.info("Yêu cầu OT mới tạo bởi User: {} (ID: {})", requester.getFullName(), requester.getEmployeeCode());

        return OtRequestMapper.toResponseDTO(savedRequest);
    }


    // --- 2. CHỨC NĂNG ADMIN/MANAGER: CẬP NHẬT TRẠNG THÁI ---
    @Override
    public OtRequestResponseDTO updateRequestStatus(Long requestId, String approverLoginId, String newStatus) {

        // 1. Tìm Yêu cầu OT gốc
        OtRequests existingRequest = otRequestsRepository.findById(requestId)
                .orElseThrow(() -> new BusinessException(ErrorCode.ORDER_NOT_FOUND, "Yêu cầu OT không tồn tại."));

        // 2. Kiểm tra tính hợp lệ của người phê duyệt (Approver)
        Users currentApprover = findUserByLoginId(approverLoginId);

        // Kiểm tra: Người phê duyệt hiện tại có phải là người được chỉ định phê duyệt ban đầu không?
        if (!existingRequest.getApprover().getUserId().equals(currentApprover.getUserId())) {
            throw new BusinessException(ErrorCode.UNAUTHORIZED, "Bạn không có quyền phê duyệt yêu cầu này.");
        }

        // Kiểm tra: Yêu cầu đã được xử lý chưa?
        if (existingRequest.getStatus() != OtRequestStatus.PENDING) {
            throw new BusinessException(ErrorCode.ORDER_INVALID_STATUS, "Yêu cầu này đã được xử lý trước đó.");
        }

        // 3. Cập nhật trạng thái
        OtRequestStatus statusToSet;
        String finalStatus = newStatus.toUpperCase();
        try {
            // Chuyển đổi String input thành Enum (Ví dụ: "APPROVED" -> OtRequestStatus.APPROVED)
            statusToSet = OtRequestStatus.valueOf(newStatus.toUpperCase());
        } catch (IllegalArgumentException e) {
            // Ném lỗi nếu String không khớp với bất kỳ Enum nào
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Trạng thái mới không hợp lệ.");
        }

        // Chỉ cho phép APPROVED hoặc REJECTED (Ngăn chặn chuyển thành PENDING/giá trị khác)
        if (statusToSet != OtRequestStatus.APPROVED && statusToSet != OtRequestStatus.REJECTED) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Trạng thái chỉ có thể là APPROVED hoặc REJECTED.");
        }

        existingRequest.setStatus(statusToSet); // Gán giá trị Enum đã được xác thực


        OtRequests updatedRequest = otRequestsRepository.save(existingRequest);
        logger.info("Yêu cầu OT ID={} đã được cập nhật trạng thái thành: {}", requestId, finalStatus);

        return OtRequestMapper.toResponseDTO(updatedRequest);
    }


    // --- 3. CHỨC NĂNG XEM/BÁO CÁO (ADMIN/USER) ---

    @Override
    public List<OtRequestResponseDTO> getAllRequests(String filterStatus) {
        List<OtRequests> requests;
        if (filterStatus != null && !filterStatus.isEmpty()) {
            requests = otRequestsRepository.findAllByStatus(filterStatus.toUpperCase());
        } else {
            requests = otRequestsRepository.findAll();
        }

        // Chuyển List<Entity> sang List<DTO>
        return requests.stream()
                .map(OtRequestMapper::toResponseDTO)
                .collect(Collectors.toList());
    }

    @Override
    public List<OtRequestResponseDTO> getRequestsByRequester(String requesterLoginId) {
        Users requester = findUserByLoginId(requesterLoginId);

        List<OtRequests> requests = otRequestsRepository.findAllByUser(requester);

        // Chuyển List<Entity> sang List<DTO>
        return requests.stream()
                .map(OtRequestMapper::toResponseDTO)
                .collect(Collectors.toList());
    }

    @Override
    public Optional<OtRequestResponseDTO> getRequestById(Long requestId) {
        return otRequestsRepository.findById(requestId)
                .map(OtRequestMapper::toResponseDTO); // Dùng Optional.map để chuyển đổi Entity sang DTO
    }
}