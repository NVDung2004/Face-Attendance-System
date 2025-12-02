package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.example.faceattendancesystem.enums.OtRequestStatus;
import org.example.faceattendancesystem.enums.OtType;

import java.time.LocalDateTime;

@Entity
@Table(
        name = "OT_REQUESTS",
        indexes = {
                @Index(name = "idx_user_id", columnList = "user_id"),
                @Index(name = "idx_approver_id", columnList = "approver_id"),
                @Index(name = "idx_status", columnList = "status"),
                @Index(name = "idx_request_date", columnList = "request_date")
        }
)
@NoArgsConstructor
@AllArgsConstructor
@Getter
@Setter
public class OtRequests {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long ot_request_id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user_id", nullable = false)
    private Users user;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "approver_id", nullable = false)
    private Users approver;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "processed_by")
    private Users processedBy; // ai đã duyệt/từ chối

    // Thời gian
    @Column(name = "request_date", nullable = false)
    private LocalDateTime requestDate;

    @Column(name = "request_hours", nullable = false)
    private Float requestHours;

    @Column(name = "created_at", nullable = false, updatable = false)
    private LocalDateTime createdAt;   // ĐÃ ĐÚNG camelCase

    @Column(name = "processed_at")
    private LocalDateTime processedAt;

    // Trạng thái & nội dung
    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private OtRequestStatus status;

    @Column(nullable = false, length = 1000)
    private String reason;

    @Column(name = "admin_note", length = 500)
    private String adminNote;

    // Trong class OtRequests.java
    @Column(name = "is_deleted", nullable = false)
    private Boolean deleted = Boolean.FALSE;

    @Column(name = "deleted_at")
    private LocalDateTime deletedAt;

    @Column(name = "deleted_by")
    private String deletedBy; // lưu employee_code hoặc email

    @Column(name = "ot_type", nullable = false)
    @Enumerated(EnumType.STRING)
    private OtType type;
}