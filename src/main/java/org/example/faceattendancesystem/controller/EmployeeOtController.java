// File: EmployeeOtController.java

package org.example.faceattendancesystem.controller;

import org.example.faceattendancesystem.dto.OtRegistrationDTO;
import org.example.faceattendancesystem.dto.OtRequestDTO;
import org.example.faceattendancesystem.service.OvertimeService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;
import jakarta.validation.Valid;

import java.util.List;

@RestController
@RequestMapping("/api/user/ot")
public class EmployeeOtController {

    @Autowired
    private OvertimeService overtimeService;

    // API: Gửi yêu cầu làm thêm giờ
    @PostMapping("/request")
    public ResponseEntity<String> submitOtRequest(@Valid @RequestBody OtRegistrationDTO request, Authentication authentication) {
        String principal = authentication.getName();
        try {
            String message = overtimeService.createOtRequest(request, principal);
            return ResponseEntity.ok(message);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(e.getMessage());
        }
    }

    // API: Xem lịch sử các yêu cầu OT của nhân viên
    @GetMapping("/my-requests")
    public ResponseEntity<List<OtRequestDTO>> getMyOtRequests(Authentication authentication) {
        String principal = authentication.getName();
        List<OtRequestDTO> requests = overtimeService.getMyOtRequests(principal);
        return ResponseEntity.ok(requests);
    }

    //  API MỚI: HỦY ĐƠN OT ĐANG CHỜ DUYỆT
    // URL: DELETE /api/user/ot/cancel/{requestId}
    @DeleteMapping("/cancel/{requestId}")
    public ResponseEntity<String> cancelOtRequest(@PathVariable Long requestId, Authentication authentication) {
        String principal = authentication.getName();
        try {
            String message = overtimeService.cancelOtRequest(requestId, principal);
            return ResponseEntity.ok(message);
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(e.getMessage());
        }
    }
}