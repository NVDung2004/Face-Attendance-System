package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.Getter;
import lombok.Setter;
import org.example.faceattendancesystem.enums.AttendanceOverrideType;
import org.hibernate.annotations.CreationTimestamp;

import java.time.LocalDateTime;
@Getter
@Setter
@Entity
@Table(name = "attendance_overrides")
public class AttendanceOverride {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "attendance_log_id", nullable = false)
    private AttendanceLog attendanceLog;

    @Enumerated(EnumType.STRING)
    @Column(name = "override_type", nullable = false)
    private AttendanceOverrideType overrideType;

    @Column(name = "reason", length = 500)
    private String reason;

    @Column(name = "applied_by")
    private String appliedBy;

    @CreationTimestamp
    @Column(name = "created_at")
    private LocalDateTime createdAt;


}