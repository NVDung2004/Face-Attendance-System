package org.example.faceattendancesystem.dto;

public record ManualOverrideDTO(
        String employeeCode,
        String date,
        String checkInTime,
        String checkOutTime,
        String status,
        String reason
) {}
