package org.example.faceattendancesystem.enums;

public enum AttendanceOverrideType {
    NONE("None"),
    ADMIN_CORRECTION("Admin Correction"),
    SYSTEM_ADJUSTMENT("System Adjustment"),
    MANUAL_ENTRY("Manual Entry"),
    LEAVE_ADJUSTMENT("Leave Adjustment"),
    CORRECTION("Correction"),
    EXCUSE_LATE("Excuse Late"),  // ✅ THÊM MỚI
    OT("Overtime");  // ✅ THÊM MỚI

    private final String description;

    AttendanceOverrideType(String description) {
        this.description = description;
    }

    public String getDescription() {
        return description;
    }

    @Override
    public String toString() {
        return description;
    }
}