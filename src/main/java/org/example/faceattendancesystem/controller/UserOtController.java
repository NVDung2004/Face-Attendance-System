package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
import lombok.extern.slf4j.Slf4j;
import org.example.faceattendancesystem.dto.OtRequestCreateDTO;
import org.example.faceattendancesystem.dto.OtRequestResponseDTO;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.service.OtRequestService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.web.bind.annotation.*;

import java.util.List;
@Slf4j
@RestController
@RequestMapping("/api/user/ot-requests")
@PreAuthorize("hasRole('EMPLOYEE')") // Chỉ nhân viên mới có thể tạo/xem yêu cầu của họ
public class UserOtController {

    @Autowired
    private OtRequestService otRequestService;

    // Helper method để lấy Employee Code từ JWT (được lưu trong SecurityContextHolder)
    private String getRequesterLoginId() {
        //Authentication là object lưu thông tin user hiện tại và quyền của họ trong request. Spring Security dùng nó để xác thực, ủy quyền và controller/service có thể lấy ra ai đang gọi API.
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        // Lấy định danh (email/employeeCode) từ JWT Subject
        return authentication.getName();
    }

    // --- 1. TẠO YÊU CẦU OT ---
    // POST /api/user/ot-requests
    @PostMapping
    public ResponseEntity<OtRequestResponseDTO> createOtRequest(@Valid @RequestBody OtRequestCreateDTO request) {
        String requesterLoginId = getRequesterLoginId();

        // 1. LOG ĐẦU VÀO (INPUT)
        log.info("--- START OT REQUEST ---");
        log.debug("Requester Login ID (from JWT): {}", requesterLoginId);
        log.debug("Request DTO received: ApproverEmail={}, RequestHours={}",
                request.getApproverEmail(), request.getRequestHours()); // Log các trường quan trọng từ DTO

        // 2. GỌI SERVICE
        OtRequestResponseDTO response = otRequestService.createRequest(requesterLoginId, request);

        // 3. LOG ĐẦU RA (OUTPUT)
        log.debug("OT Request created successfully. ID: {}, Status: {}",
                response.getOtRequestId(), response.getStatus());
        log.info("--- END OT REQUEST ---");

        return ResponseEntity.ok(response);
    }

    // --- 2. XEM LỊCH SỬ YÊU CẦU CÁ NHÂN ---
    // GET /api/user/ot-requests
    @GetMapping
    public ResponseEntity<List<OtRequestResponseDTO>> getMyOtRequests() {
        String requesterLoginId = getRequesterLoginId();

        List<OtRequestResponseDTO> requests = otRequestService.getRequestsByRequester(requesterLoginId);
        if (requests.isEmpty()) {
            throw new BusinessException(ErrorCode.LIST_EMPTY);
        }
        return ResponseEntity.ok(requests);
    }
}