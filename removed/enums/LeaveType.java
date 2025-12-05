//package org.example.faceattendancesystem.enums;
//
//import lombok.Getter;
//
//@Getter
//public enum LeaveType {
//
//    // ===== LOẠI PHÉP (bản chất có lương hay không) =====
//    ANNUAL_LEAVE("Nghỉ phép năm", true),
//    SICK_LEAVE("Nghỉ ốm", true),
//    EMERGENCY_LEAVE("Nghỉ khẩn cấp", true),
//    MATERNITY_LEAVE("Nghỉ thai sản", true),
//    PATERNITY_LEAVE("Nghỉ khi vợ sinh", true),
//    COMPENSATORY_LEAVE("Nghỉ bù", true),
//
//    PERSONAL_LEAVE("Nghỉ việc riêng", false),
//    UNPAID_LEAVE("Nghỉ không lương", false),
//    OTHER("Khác", false),
//
//    // ===== HÌNH THỨC NGHỈ (cả ngày hay nửa ngày) – KHÔNG ẢNH HƯỞNG LƯƠNG =====
//    HALF_DAY("Nửa ngày", false),           // ← Không dùng để tính lương
//    FULL_DAY("Cả ngày", false),            // ← Không dùng để tính lương
//    LATE_ARRIVAL("Đi muộn có phép", false); // ← Đặc biệt: không trừ lương
//
//    private final String displayName;
//    private final boolean paid;  // true = có lương, false = không lương
//
//    LeaveType(String displayName, boolean paid) {
//        this.displayName = displayName;
//        this.paid = paid;
//    }
//
//    @Override
//    public String toString() {
//        return displayName;
//    }
//
//    // CHUẨN DOANH NGHIỆP 100%
//    public boolean isPaid() {
//        return paid;
//    }
//
//    public boolean isUnpaid() {
//        return !paid;
//    }
//
//    // Bonus: Dễ mở rộng sau này
//    public boolean isFullDayType() {
//        return this == FULL_DAY || this == HALF_DAY || this == LATE_ARRIVAL;
//    }
//}