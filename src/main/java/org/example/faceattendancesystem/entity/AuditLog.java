package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;

/**
 * Entity để ghi lại tất cả các thao tác quan trọng của Admin
 * Phục vụ mục đích audit trail và compliance
 */
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@Entity
@Table(name = "AUDIT_LOG", indexes = {
    @Index(name = "idx_audit_timestamp", columnList = "timestamp"),
    @Index(name = "idx_audit_action", columnList = "action"),
    @Index(name = "idx_audit_performer", columnList = "performed_by")
})
public class AuditLog {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "audit_id")
    private Long auditId;

    /**
     * Tên hành động: 
     * - OVERRIDE_ATTENDANCE
     * - APPROVE_OT
     * - REJECT_OT
     * - RESET_PASSWORD
     * - DELETE_USER
     * - DELETE_FACE_VECTOR
     * - MANUAL_EDIT_LOG
     */
    @Column(name = "action", nullable = false, length = 100)
    private String action;

    /**
     * Email hoặc Employee Code của admin thực hiện
     */
    @Column(name = "performed_by", nullable = false, length = 100)
    private String performedBy;

    /**
     * Loại entity bị tác động: Users, AttendanceLog, OtRequest, etc.
     */
    @Column(name = "target_entity", nullable = false, length = 50)
    private String targetEntity;

    /**
     * ID của entity bị tác động
     */
    @Column(name = "target_id", nullable = false, length = 100)
    private String targetId;

    /**
     * Giá trị cũ trước khi sửa (JSON format)
     */
    @Column(name = "old_value", columnDefinition = "TEXT")
    private String oldValue;

    /**
     * Giá trị mới sau khi sửa (JSON format)
     */
    @Column(name = "new_value", columnDefinition = "TEXT")
    private String newValue;

    /**
     * Lý do thực hiện hành động (nếu có)
     */
    @Column(name = "reason", length = 500)
    private String reason;

    /**
     * IP address của admin (nếu cần tracking)
     */
    @Column(name = "ip_address", length = 45)
    private String ipAddress;

    /**
     * Thời điểm thực hiện
     */
    @Column(name = "timestamp", nullable = false)
    private LocalDateTime timestamp;

    /**
     * Trạng thái: SUCCESS, FAILED
     */
    @Column(name = "status", length = 20)
    private String status;

    @PrePersist
    protected void onCreate() {
        if (timestamp == null) {
            timestamp = LocalDateTime.now();
        }
        if (status == null) {
            status = "SUCCESS";
        }
    }
}
