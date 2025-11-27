package org.example.faceattendancesystem.enums;

public enum AttendanceStatus {
    PRESENT("Present"),
    ABSENT("Absent"),
    LATE("Late"),
    ON_TIME("On Time"),  // ✅ THÊM MỚI
    EARLY_LEAVE("Early Leave"),
    LEAVE("On Leave"),
    OVERTIME("Overtime"),
    INCOMPLETE("Incomplete"),
    FULL_TIME("Full Time"),  // ✅ THÊM MỚI
    LATE_EARLY_LEAVE("Late & Early Leave");  // ✅ THÊM MỚI

    private final String displayName;

    AttendanceStatus(String displayName) {
        this.displayName = displayName;
    }

    public String getDisplayName() {
        return displayName;
    }

    @Override
    public String toString() {
        return displayName;
    }
}