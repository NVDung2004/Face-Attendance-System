//package org.example.faceattendancesystem.controller;
//
//import jakarta.validation.Valid;
//import lombok.extern.slf4j.Slf4j;
//import org.example.faceattendancesystem.dto.OtRequestResponseDTO;
//import org.example.faceattendancesystem.exception.BusinessException;
//import org.example.faceattendancesystem.exception.ErrorCode;
//import org.example.faceattendancesystem.service.OtRequestService;
//import org.springframework.beans.factory.annotation.Autowired;
//import org.springframework.http.ResponseEntity;
//import org.springframework.security.access.prepost.PreAuthorize;
//import org.springframework.security.core.Authentication;
//import org.springframework.security.core.context.SecurityContextHolder;
//import org.springframework.web.bind.annotation.*;
//
//import java.util.List;
//import java.util.Map;
//@Slf4j
//@RestController
//@RequestMapping("/api/admin/ot-requests")
//@PreAuthorize("hasRole('ADMIN')") // Chỉ Admin mới có quyền phê duyệt/xem báo cáo
//public class AdminOtController {
//
//    @Autowired
//    private OtRequestService otRequestService;
//
//    // Helper method để lấy Login ID của người phê duyệt (Admin/Manager)
//    private String getApproverLoginId() {
//        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
//        return authentication.getName();
//    }
//
//    // --- 1. XEM TẤT CẢ YÊU CẦU OT (CÓ LỌC THEO TRẠNG THÁI) ---
//    // GET /api/admin/ot-requests
//    // GET /api/admin/ot-requests?status=PENDING
//    @GetMapping
//    public ResponseEntity<List<OtRequestResponseDTO>> getAllOtRequests(
//            @RequestParam(required = false) String status) {
//
//        String adminLoginId = getApproverLoginId();
//
//        log.info("--- ADMIN {} XEM DANH SÁCH YÊU CẦU OT ---", adminLoginId);
//        log.info("Lọc theo trạng thái: {}", status != null ? status : "TẤT CẢ");
//
//        List<OtRequestResponseDTO> requests = otRequestService.getAllRequests(status);
//
//        // Không ném lỗi nếu rỗng → trả [] là đúng chuẩn REST API
//        log.info("Tìm thấy {} yêu cầu OT", requests.size());
//        log.info("--- KẾT THÚC XEM DANH SÁCH ---");
//
//        return ResponseEntity.ok(requests);
//    }
//
//    // --- 2. DUYỆT HOẶC TỪ CHỐI YÊU CẦU OT ---
//    // PUT /api/admin/ot-requests/{requestId}
//    @PutMapping("/{requestId}")
//    public ResponseEntity<OtRequestResponseDTO> updateOtRequestStatus(
//            @PathVariable Long requestId,
//            @RequestBody Map<String, String> body) {
//
//        String adminLoginId = getApproverLoginId();
//
//        log.info("--- ADMIN {} XỬ LÝ YÊU CẦU OT ID: {} ---", adminLoginId, requestId);
//
//        String newStatus = body.get("status");
//        if (newStatus == null || newStatus.trim().isEmpty()) {
//            throw new BusinessException(ErrorCode.INVALID_INPUT, "Thiếu trường 'status'");
//        }
//
//        String adminNote = body.get("adminNote"); // có thể null → vẫn hợp lệ
//
//        if (!List.of("APPROVED", "REJECTED").contains(newStatus.toUpperCase())) {
//            throw new BusinessException(ErrorCode.INVALID_INPUT, "Trạng thái chỉ được là APPROVED hoặc REJECTED");
//        }
//
//        // GỌI ĐÚNG 4 THAM SỐ
//        OtRequestResponseDTO updated = otRequestService.updateRequestStatus(
//                requestId, adminLoginId, newStatus.toUpperCase(), adminNote);
//
//        log.info("Yêu cầu OT ID {} đã được {} thành công!", requestId, updated.getStatus());
//        log.info("--- KẾT THÚC XỬ LÝ ---");
//
//        return ResponseEntity.ok(updated);
//    }
//
//    // --- 3. XEM CHI TIẾT 1 YÊU CẦU OT ---
//    // GET /api/admin/ot-requests/{requestId}
//    @GetMapping("/{requestId}")
//    public ResponseEntity<OtRequestResponseDTO> getOtRequestDetail(@PathVariable Long requestId) {
//        String adminLoginId = getApproverLoginId();
//
//        log.info("Admin {} xem chi tiết yêu cầu OT ID: {}", adminLoginId, requestId);
//
//        OtRequestResponseDTO request = otRequestService.getRequestById(requestId)
//                .orElseThrow(() -> new BusinessException(ErrorCode.ORDER_NOT_FOUND,
//                        "Không tìm thấy yêu cầu OT với ID: " + requestId));
//
//        return ResponseEntity.ok(request);
//    }
//    // 1. XÓA THẬT KHỎI DB - Chỉ Admin
//    @DeleteMapping("/{requestId}/hard")
//    @PreAuthorize("hasRole('ADMIN')")
//    public ResponseEntity<?> hardDeleteOtRequest(@PathVariable Long requestId) {
//        String adminLoginId = getApproverLoginId();
//        log.info("--- ADMIN {} YÊU CẦU XÓA VĨNH VIỄN OT ID: {} ---", adminLoginId, requestId);
//
//        otRequestService.hardDeleteOtRequest(requestId, adminLoginId);
//
//        return ResponseEntity.ok(Map.of(
//                "success", true,
//                "type", "HARD_DELETE",
//                "message", "Đã xóa vĩnh viễn yêu cầu OT khỏi hệ thống!"
//        ));
//    }
//
//    // 2. ẨN YÊU CẦU (Soft Delete) - Admin + Lead team
//    @DeleteMapping("/{requestId}")
//    public ResponseEntity<?> softDeleteOtRequest(@PathVariable Long requestId) {
//        String currentUserLoginId = getApproverLoginId();
//        log.info("--- {} YÊU CẦU ẨN OT ID: {} ---", currentUserLoginId, requestId);
//
//        otRequestService.softDeleteOtRequest(requestId, currentUserLoginId);
//
//        return ResponseEntity.ok(Map.of(
//                "success", true,
//                "type", "SOFT_DELETE",
//                "message", "Đã ẩn yêu cầu OT thành công! (Có thể khôi phục sau)"
//        ));
//    }
//}