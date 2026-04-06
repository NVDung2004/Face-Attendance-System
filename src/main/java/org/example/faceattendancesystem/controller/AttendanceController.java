package org.example.faceattendancesystem.controller;



import org.example.faceattendancesystem.dto.AttendanceRequestDTO;

import org.example.faceattendancesystem.dto.AttendanceResponseDTO;

import org.example.faceattendancesystem.entity.ShiftConfig;

import org.example.faceattendancesystem.exception.BusinessException;

import org.example.faceattendancesystem.repository.AttendanceLogRepository;

import org.example.faceattendancesystem.repository.UsersRepository;

import org.example.faceattendancesystem.service.AttendanceService;

import org.example.faceattendancesystem.service.ShiftConfigService;

import org.slf4j.Logger;

import org.slf4j.LoggerFactory;

import org.springframework.beans.factory.annotation.Autowired;

import org.springframework.http.HttpStatus;

import org.springframework.http.ResponseEntity;

import org.springframework.web.bind.annotation.*;



import java.time.LocalDate;

import java.util.List;

import java.util.Map;



@RestController

@RequestMapping("/api/attendance") // Giữ nguyên base path

public class AttendanceController {



    private final Logger logger = LoggerFactory.getLogger(AttendanceController.class);



    // Xóa ShiftConfigRepository, UsersRepository, AttendanceLogRepository nếu chỉ dùng Service

    @Autowired private AttendanceService attendanceService;

    @Autowired private ShiftConfigService shiftConfigService; // Cần dùng để lấy giờ ca công khai



    /**

     * Main: Process Check-in / Check-out (Core Function)

     * POST /api/attendance/process

     */

    @PostMapping("/process")

    public ResponseEntity<AttendanceResponseDTO> processAttendance(@RequestBody AttendanceRequestDTO request) {

        try {

            AttendanceResponseDTO response = attendanceService.processAttendance(request);

            return ResponseEntity.ok(response);

        } catch (BusinessException e) {

            logger.warn(e.getMessage());

            throw e;

        }

    }



    /**

     * Public: Lấy tổng hợp chấm công hôm nay (CHO MÀN HÌNH LỚN Ở CỔNG)

     * GET /api/attendance/today-summary

     */

    @GetMapping("/today-summary")

    public ResponseEntity<List<AttendanceResponseDTO>> getTodaySummary() {

        try {

            List<AttendanceResponseDTO> summary = attendanceService.getTodaySummary();

            logger.info("Truy xuất tổng hợp chấm công hôm nay: {} nhân viên", summary.size());

            return ResponseEntity.ok(summary);

        } catch (Exception e) {

            logger.error("Lỗi lấy today summary: {}", e.getMessage());

            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(List.of());

        }

    }



    /**

     * Public - Hiển thị thông tin ca làm việc + số người đã check-in hôm nay

     * GET /api/attendance/public/dashboard

     */


    @GetMapping("/shift-time")
    public ResponseEntity<?> getPublicShiftTime() {
        try {

            logger.info("Getting shift time for public display...");

            Map<String, String> shiftTime = shiftConfigService.getCurrentShiftTime();



            logger.info("Public shift time retrieved: {} - {}",

                    shiftTime.get("startTime"), shiftTime.get("endTime"));



            return ResponseEntity.ok(shiftTime);



        } catch (Exception e) {

            logger.error("Error getting public shift time: {}", e.getMessage(), e);



            // Trả về giá trị mặc định ngay cả khi lỗi

            return ResponseEntity.ok(Map.of(

                    "startTime", "08:00",

                    "endTime", "17:00",

                    "updatedAt", "Error",

                    "status", "error",

                    "message", "Failed to retrieve shift config, displaying default time."

            ));

        }

    }

}