package org.example.faceattendancesystem.controller;

import org.example.faceattendancesystem.service.ShiftConfigService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.Map;

@RestController
@RequestMapping("/api/admin")
@PreAuthorize("hasRole('ADMIN')")
public class AdminShiftController {

    private final Logger logger = LoggerFactory.getLogger(AdminShiftController.class);

    @Autowired
    private ShiftConfigService shiftConfigService;

    /**
     * Admin: Set shift time (Global)
     * POST /api/admin/set-shift-time
     */
    @PostMapping("/set-shift-time")
    public ResponseEntity<Map<String, String>> setShiftTime(@RequestBody Map<String, String> request) {
        try {
            String startTime = request.get("startTime");
            String endTime = request.get("endTime");

            if (startTime == null || endTime == null) {
                return ResponseEntity.badRequest().body(Map.of("error", "startTime and endTime are required"));
            }

            logger.info("Setting shift time: {} - {}", startTime, endTime);

            //  Dùng ShiftConfigService
            boolean result = shiftConfigService.setGlobalShiftTime(startTime, endTime);

            if (result) {
                return ResponseEntity.ok(Map.of("message", "Shift time updated successfully"));
            } else {
                return ResponseEntity.badRequest().body(Map.of("error", "Failed to update shift time"));
            }

        } catch (Exception e) {
            logger.error("Error in setShiftTime controller: {}", e.getMessage(), e);
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    /**
     * Admin: Get current shift time
     * GET /api/admin/shift-time
     */
    @GetMapping("/shift-time")
    public ResponseEntity<?> getCurrentShiftTime() {
        try {
            //  Dùng ShiftConfigService
            Map<String, String> shiftTime = shiftConfigService.getCurrentShiftTime();
            return ResponseEntity.ok(shiftTime);
        } catch (Exception e) {
            logger.error("Error getting shift time: {}", e.getMessage(), e);
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }
}