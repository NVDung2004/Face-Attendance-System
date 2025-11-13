package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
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
import java.util.Map;

@RestController
@RequestMapping("/api/admin/ot-requests")
@PreAuthorize("hasRole('ADMIN')") // Chỉ Admin mới có quyền phê duyệt/xem báo cáo
public class AdminOtController {

    @Autowired
    private OtRequestService otRequestService;

    // Helper method để lấy Login ID của người phê duyệt (Admin/Manager)
    private String getApproverLoginId() {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        return authentication.getName();
    }

    // --- 1. XEM TẤT CẢ YÊU CẦU (Báo cáo) ---
    // GET /api/admin/ot-requests?status=PENDING
    @GetMapping
    public ResponseEntity<List<OtRequestResponseDTO>> getAllOtRequests(@RequestParam(required = false) String status) {

        List<OtRequestResponseDTO> requests = otRequestService.getAllRequests(status);
        if (requests.isEmpty() && status == null) {
            throw new BusinessException(ErrorCode.LIST_EMPTY);
        }
        return ResponseEntity.ok(requests);
    }

    // --- 2. CẬP NHẬT TRẠNG THÁI (Phê duyệt/Từ chối) ---
    // PUT /api/admin/ot-requests/{requestId}
    @PutMapping("/{requestId}")
    public ResponseEntity<OtRequestResponseDTO> updateOtRequestStatus(@PathVariable Long requestId,
                                                                      @RequestBody Map<String, String> updateBody) {
        // Lấy ID người phê duyệt từ Token JWT (để ghi vào log/DB)
        String approverLoginId = getApproverLoginId();

        // Đảm bảo client gửi trường 'status'
        if (!updateBody.containsKey("status")) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Thiếu trường 'status' trong yêu cầu cập nhật.");
        }
        String newStatus = updateBody.get("status");

        OtRequestResponseDTO response = otRequestService.updateRequestStatus(requestId, approverLoginId, newStatus);
        return ResponseEntity.ok(response);
    }
}