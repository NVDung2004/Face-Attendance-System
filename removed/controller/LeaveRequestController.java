//package org.example.faceattendancesystem.controller;
//
//import jakarta.validation.Valid;
//import lombok.RequiredArgsConstructor;
//import org.example.faceattendancesystem.dto.LeaveRequestAdminDTO;
//import org.example.faceattendancesystem.dto.LeaveRequestDTO;
//import org.example.faceattendancesystem.entity.LeaveRequest;
//import org.example.faceattendancesystem.entity.Users;
//import org.example.faceattendancesystem.exception.BusinessException;
//import org.example.faceattendancesystem.exception.ErrorCode;
//import org.example.faceattendancesystem.repository.UsersRepository;
//import org.example.faceattendancesystem.service.LeaveRequestService;
//import org.springframework.beans.factory.annotation.Autowired;
//import org.springframework.http.ResponseEntity;
//import org.springframework.security.access.prepost.PreAuthorize;
//import org.springframework.security.core.Authentication;
//import org.springframework.web.bind.annotation.*;
//
//import java.time.LocalDate;
//import java.util.List;
//
//@RestController
//@RequestMapping("/api/leave")
//@RequiredArgsConstructor
//public class LeaveRequestController {
// @Autowired
// private UsersRepository usersRepository;
//    private final LeaveRequestService leaveRequestService;
//
//    // Nhân viên xin nghỉ phép
//    @PostMapping("/request")
//    @PreAuthorize("hasRole('EMPLOYEE') or hasRole('ADMIN')")
//    public ResponseEntity<LeaveRequest> requestLeave(
//            Authentication authentication,
//            @Valid @RequestBody LeaveRequestDTO request) {
//
//        String identifier = authentication.getName(); // loginId/employeeCode từ JWT
//        LeaveRequest created = leaveRequestService.createLeaveRequest(identifier, request);
//        return ResponseEntity.ok(created);
//    }
//
//    // Admin: Xem tất cả đơn chờ duyệt
//    @GetMapping("/pending")
//    @PreAuthorize("hasRole('ADMIN')")
//    public ResponseEntity<List<LeaveRequestAdminDTO>> getPendingLeaves() {
//        List<LeaveRequestAdminDTO> dtos = leaveRequestService.getPendingLeaves(); // dùng method DTO
//        return ResponseEntity.ok(dtos);
//    }
//
//
//    // Admin: Duyệt đơn
//    @PostMapping("/approve/{id}")
//    @PreAuthorize("hasRole('ADMIN')")
//    public ResponseEntity<LeaveRequest> approveLeave(
//            @PathVariable Long id,
//            @RequestParam(required = false) String note) {
//
//        LeaveRequest approved = leaveRequestService.approveLeave(id, note);
//        return ResponseEntity.ok(approved);
//    }
//
//    // Admin: Từ chối đơn
//    @PostMapping("/reject/{id}")
//    @PreAuthorize("hasRole('ADMIN')")
//    public ResponseEntity<LeaveRequest> rejectLeave(
//            @PathVariable Long id,
//            @RequestParam String reason) {
//
//        if (reason == null || reason.trim().isEmpty()) {
//            throw new BusinessException(ErrorCode.INVALID_INPUT, "Lý do từ chối là bắt buộc");
//        }
//
//        LeaveRequest rejected = leaveRequestService.rejectLeave(id, reason);
//        return ResponseEntity.ok(rejected);
//    }
//
//    // Xem đơn của chính mình
//    @GetMapping("/my-leaves")
//    @PreAuthorize("hasRole('EMPLOYEE') or hasRole('ADMIN')")
//    public ResponseEntity<List<LeaveRequest>> getMyLeaves(Authentication authentication) {
//        String emailOrCode = authentication.getName();
//        Users user = usersRepository.findByEmail(emailOrCode)
//                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Người dùng không tồn tại"));
//        String employeeCode = user.getEmployeeCode();
//        List<LeaveRequest> leaves = leaveRequestService.getLeavesByEmployeeCode(employeeCode);
//        System.out.println("My Leaves Response: " + leaves);
//        return ResponseEntity.ok(leaves);
//    }
//
//
//
//    // Admin xem đơn của bất kỳ nhân viên nào | Nhân viên chỉ xem được của mình
//    @GetMapping("/employee/{employeeCode}")
//    @PreAuthorize("hasRole('ADMIN') OR #employeeCode == authentication.name")
//    public ResponseEntity<List<LeaveRequest>> getEmployeeLeaves(@PathVariable String employeeCode) {
//        return ResponseEntity.ok(leaveRequestService.getLeavesByEmployeeCode(employeeCode));
//    }
//
//    // Admin: Lấy danh sách nghỉ có phép theo ngày
//    @GetMapping("/by-date/{date}")
//    @PreAuthorize("hasRole('ADMIN')")
//    public ResponseEntity<List<LeaveRequest>> getApprovedLeavesByDate(@PathVariable String date) {
//        LocalDate localDate;
//        try {
//            localDate = LocalDate.parse(date);
//        } catch (Exception e) {
//            throw new BusinessException(ErrorCode.INVALID_INPUT, "Định dạng ngày không hợp lệ (YYYY-MM-DD)");
//        }
//        return ResponseEntity.ok(leaveRequestService.getApprovedLeavesByDate(localDate));
//    }
//}