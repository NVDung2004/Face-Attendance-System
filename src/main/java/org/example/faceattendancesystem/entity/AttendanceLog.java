package org.example.faceattendancesystem.entity;
import org.example.faceattendancesystem.enums.AttendanceStatus;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.example.faceattendancesystem.enums.OtApprovalStatus;
import org.hibernate.annotations.ManyToAny;

import java.time.LocalDate;
import java.time.LocalDateTime;
@Getter//Tạo phương thức getter(); hiển thị dữ liệu
@Setter// Tạo phương thức setter(); Lưu dữ liệu
@Entity
@Table(name = "ATTENDANCE_LOG", indexes = {
        @Index(name = "idx_attendance_user_date", columnList = "user_id, work_date"),
        @Index(name = "idx_attendance_work_date", columnList = "work_date"),
        @Index(name = "idx_attendance_checkout_null", columnList = "user_id, work_date, check_out_time"),
        @Index(name = "idx_attendance_checkin_time", columnList = "user_id, check_in_time"),
        @Index(name = "idx_attendance_ot_status", columnList = "ot_approval_status, work_date")
})@AllArgsConstructor // Tạo Constructor có tham số
@NoArgsConstructor  // Tạo Constructor không có tham số

public class AttendanceLog {

    /** 1.Nhóm về PK và FK*/
    @GeneratedValue(strategy = GenerationType.IDENTITY) //Dùng để xác định đâu là PK (primary key)// Hệ thống tự động sinh số sau khi mỗi record được tạo ra(vd lúc này PK=1)
    @Id//Tạo ra primary key bên dưới
    @Column(name = "attendance_log_id", updatable = false, nullable = false)
    private Long attendance_log_id;
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user_id") // tên cột trong DB
    private Users user;




    /** 2.Nhóm về thời gian*/
    @Column(name = "check_in_time")
    private LocalDateTime checkInTime;

    @Column(name = "check_out_time")
    private LocalDateTime checkOutTime;

    @Column(name = "ot_minutes")
    private Integer otMinutes;

    @Column(name = "total_working_minutes", nullable = false)
    private Integer totalWorkingMinutes = 0;

    @Column(name = "created_at")
    private LocalDateTime createdAt;

    @Column(name = "work_date")
    private LocalDate workDate;
    @Column(name = "updated_at")
    private LocalDateTime updatedAt;
    /** 3.Nhóm về tình trạng*/
    @Enumerated(EnumType.STRING)
    @Column(name = "attendance_status", nullable = false)
    private AttendanceStatus attendanceStatus;
    @Column(name = "note")
    private String note;
    // Thêm vào class AttendanceLog
    @Column(name = "is_overridden", nullable = false)
    private boolean isOverridden = false;

    @Column(name = "official_check_in_time")
    private LocalDateTime officialCheckInTime;

    @Column(name = "official_check_out_time")
    private LocalDateTime officialCheckOutTime;

    @Enumerated(EnumType.STRING)
    @Column(name = "official_status")
    private AttendanceStatus officialStatus;

    @Enumerated(EnumType.STRING)
    @Column(name = "ot_approval_status", nullable = false, columnDefinition = "VARCHAR(15)")
    private OtApprovalStatus otApprovalStatus;

    @Column(name = "ot_review_note", length = 500)
    private String otReviewNote;
}

