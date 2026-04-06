package org.example.faceattendancesystem.dto;

/**
 * DTO để Admin sửa tay log chấm công
 * 
 * Fields:
 * - checkInTime, checkOutTime: Sửa tay giờ
 * - status: Trạng thái (ON_TIME, LATE, EARLY_LEAVE, etc)
 * - reason: Lý do sửa tay
 */
public record ManualOverrideDTO(
        String employeeCode,
        String date,
        String checkInTime,
        String checkOutTime,
        String status,
        String reason
) {}

