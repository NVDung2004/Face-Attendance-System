package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
import org.example.faceattendancesystem.dto.AttendanceRequestDTO;
import org.example.faceattendancesystem.dto.AttendanceResponseDTO;
import org.example.faceattendancesystem.dto.FaceRegisterRequestDTO;
import org.example.faceattendancesystem.service.AttendanceService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/attendance")
public class AttendanceController {
    @Autowired
    private AttendanceService attendanceService;

    /**
     * Endpoint xử lý cả Check-in và Check-out.
     * Yêu cầu: Token JWT của USER hoặc ADMIN.
     */
    @PostMapping("/process")
    @PreAuthorize("hasRole('USER') or hasRole('ADMIN')")
    public ResponseEntity<AttendanceResponseDTO> processAttendance(@Valid @RequestBody AttendanceRequestDTO request) {
        // Chuyển giao logic xác thực khuôn mặt, tính giờ, và lưu DB cho Service
        AttendanceResponseDTO response = attendanceService.processAttendance(request);
        return ResponseEntity.ok(response);
    }

    /**
     * Endpoint để Admin đăng ký hoặc cập nhật Face Vector cho nhân viên.
     * POST /api/attendance/admin/register-face
     * Yêu cầu: Token JWT của ADMIN.
     */
    @PostMapping("/admin/register-face")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Void> registerFace(@Valid @RequestBody FaceRegisterRequestDTO request) {
        // Tái sử dụng AttendanceRequestDTO vì nó có EmployeeCode và FaceVectorBase64
        attendanceService.registerFaceVector(request.getEmployeeCode(), request.getFaceVectorBase64());
        // Trả về HTTP 204 No Content, báo hiệu thao tác thành công.
        return ResponseEntity.noContent().build();
    }


}
