package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.Data;
import org.example.faceattendancesystem.enums.OtApprovalStatus;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Entity
@Data
@Table(name = "OT_REQUESTS")
public class OtRequest {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    // Người gửi yêu cầu
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "user_id", nullable = false)
    private Users user;

    @Column(name = "request_date", nullable = false)
    private LocalDate requestDate; // Ngày xin OT

    @Column(name = "hours_requested", nullable = false)
    private Double hoursRequested; // Số giờ OT (ví dụ: 2.5)

    @Column(name = "reason", length = 500)
    private String reason;

    @Enumerated(EnumType.STRING)
    @Column(name = "status", nullable = false, columnDefinition = "VARCHAR(15)")
    private OtApprovalStatus status;

    @Column(name = "created_at", updatable = false)
    private LocalDateTime createdAt = LocalDateTime.now();

    // Người duyệt (nếu cần)
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "approved_by")
    private Users approver;

    @Column(name = "review_note", length = 500)
    private String reviewNote;

    @Column(name = "reviewed_at")
    private LocalDateTime reviewedAt;
}