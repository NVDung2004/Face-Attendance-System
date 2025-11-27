package org.example.faceattendancesystem.enums;

import lombok.Getter;

@Getter
public enum LeaveType {

    // ----- Full Leave Types -----
    ANNUAL_LEAVE("Annual Leave"),
    SICK_LEAVE("Sick Leave"),
    EMERGENCY_LEAVE("Emergency Leave"),
    MATERNITY_LEAVE("Maternity Leave"),
    PATERNITY_LEAVE("Paternity Leave"),
    PERSONAL_LEAVE("Personal Leave"),
    STUDY_LEAVE("Study Leave"),
    UNPAID_LEAVE("Unpaid Leave"),
    COMPENSATORY_LEAVE("Compensatory Leave"),
    OTHER("Other"),

    // ----- Extra Types Required -----
    HALF_DAY("Half Day"),
    FULL_DAY("Full Day"),
    LATE_ARRIVAL("Late Arrival");

    private final String displayName;

    LeaveType(String displayName) {
        this.displayName = displayName;
    }

    @Override
    public String toString() {
        return displayName;
    }

    public boolean isPaidLeave() {
        return this == ANNUAL_LEAVE ||
                this == SICK_LEAVE ||
                this == MATERNITY_LEAVE ||
                this == PATERNITY_LEAVE ||
                this == COMPENSATORY_LEAVE;
    }

    public boolean isUnpaidLeave() {
        return this == UNPAID_LEAVE ||
                this == PERSONAL_LEAVE ||
                this == HALF_DAY ||
                this == FULL_DAY;
    }
}
