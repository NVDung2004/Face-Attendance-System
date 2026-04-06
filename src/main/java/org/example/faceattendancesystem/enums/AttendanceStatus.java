package org.example.faceattendancesystem.enums;

public enum AttendanceStatus {
    ON_TIME("Đúng giờ"),
    LATE("Đi trễ"),
    EARLY_LEAVE("Về sớm"),
    LATE_EARLY_LEAVE("Đi trễ và về sớm"),
    FULL_TIME("Hoàn thành đủ giờ"),
    ABSENT("Vắng mặt"),
    APPROVED_LEAVE("Nghỉ có phép");

    private final String displayName;

    AttendanceStatus(String displayName) {
        this.displayName = displayName;
    }

    public String getDisplayName() {
        return displayName;
    }
}