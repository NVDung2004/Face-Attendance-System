package org.example.faceattendancesystem.enums;

public enum AttendanceStatus {
    PRESENT("Present"),
    ABSENT("Absent"),
    LATE("Late"),
    ON_TIME("On Time"),
    EARLY_LEAVE("Early Leave"),
    LEAVE("On Leave"),
    OVERTIME("Overtime"),
    INCOMPLETE("Incomplete"),
    FULL_TIME("Full Time"),
    LATE_EARLY_LEAVE("Late & Early Leave");

    private final String displayName;

    AttendanceStatus(String displayName) {
        this.displayName = displayName;
    }

    public String getDisplayName() {
        return displayName;
    }

    @Override
    public String toString() {
        return this.displayName;
    }

    // THÊM HÀM NÀY ĐỂ TRÁNH LỖI KHI DÙNG valueOf() VỚI CHUỖI CÓ DẤU "&"
    public static AttendanceStatus fromDisplayName(String displayName) {
        if (displayName == null) return null;
        for (AttendanceStatus status : values()) {
            if (status.displayName.equals(displayName)) {
                return status;
            }
        }
        return null;
    }
}