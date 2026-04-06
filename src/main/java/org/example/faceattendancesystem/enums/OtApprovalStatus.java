// File: OtApprovalStatus.java

package org.example.faceattendancesystem.enums;

public enum OtApprovalStatus {
    PENDING("Chờ duyệt"),
    APPROVED("Đã duyệt"),
    REJECTED("Từ chối"),
    CANCELED("Đã hủy");

    private final String displayName;

    OtApprovalStatus(String displayName) {
        this.displayName = displayName;
    }

    public String getDisplayName() {
        return displayName;
    }
}