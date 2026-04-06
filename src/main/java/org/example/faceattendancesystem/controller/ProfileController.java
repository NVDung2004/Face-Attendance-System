package org.example.faceattendancesystem.controller;

import org.example.faceattendancesystem.dto.UserProfileDTO;
import org.example.faceattendancesystem.service.ProfileService;
import org.example.faceattendancesystem.service.impl.CustomUserDetailsImpl;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.time.LocalDate;
import java.util.Map;

@RestController
@RequestMapping("/api/profile")
public class ProfileController {

    @Autowired
    private ProfileService profileService;

    /**
     * GET /api/profile/my-info
     * Lấy thông tin profile của user đang login (EMPLOYEE + ADMIN đều dùng được)
     */
    @GetMapping("/my-info")
    @PreAuthorize("hasAnyRole('EMPLOYEE', 'ADMIN')")
    public ResponseEntity<UserProfileDTO> getMyProfile(Authentication auth) {
        String employeeCode = getCurrentEmployeeCode(auth);
        UserProfileDTO profile = profileService.getUserProfile(employeeCode);
        return ResponseEntity.ok(profile);
    }

    /**
     * GET /api/profile/today-status
     * Lấy trạng thái chấm công HÔM NAY của user
     */
    @GetMapping("/today-status")
    @PreAuthorize("hasAnyRole('EMPLOYEE', 'ADMIN')")
    public ResponseEntity<Map<String, Object>> getTodayStatus(Authentication auth) {
        String employeeCode = getCurrentEmployeeCode(auth);
        LocalDate today = LocalDate.now();
        Map<String, Object> todayStatus = profileService.getTodayAttendanceStatus(employeeCode, today);
        return ResponseEntity.ok(todayStatus);
    }

    /**
     * GET /api/profile/attendance-history?month=11&year=2025
     * Lịch sử chấm công trong tháng
     */
    @GetMapping("/attendance-history")
    @PreAuthorize("hasAnyRole('EMPLOYEE', 'ADMIN')")
    public ResponseEntity<Map<String, Object>> getAttendanceHistory(
            @RequestParam(required = false) Integer month,
            @RequestParam(required = false) Integer year,
            Authentication auth) {

        String employeeCode = getCurrentEmployeeCode(auth);

        if (month == null) month = LocalDate.now().getMonthValue();
        if (year == null) year = LocalDate.now().getYear();

        Map<String, Object> history = profileService.getMonthlyAttendanceHistory(
                employeeCode, month, year
        );

        return ResponseEntity.ok(history);
    }

    /**
     * GET /api/profile/statistics
     * Thống kê tổng quan (tháng này)
     */
    @GetMapping("/statistics")
    @PreAuthorize("hasAnyRole('EMPLOYEE', 'ADMIN')")
    public ResponseEntity<Map<String, Object>> getStatistics(Authentication auth) {
        String employeeCode = getCurrentEmployeeCode(auth);
        Map<String, Object> stats = profileService.getMonthlyStatistics(employeeCode);
        return ResponseEntity.ok(stats);
    }

    // Helper
    private String getCurrentEmployeeCode(Authentication auth) {
        // Extract từ JWT token hoặc SecurityContext
        return ((CustomUserDetailsImpl) auth.getPrincipal())
                .getUser()
                .getEmployeeCode();
    }
}