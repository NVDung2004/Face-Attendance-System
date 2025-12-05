//package org.example.faceattendancesystem.entity;
//
//import jakarta.persistence.*;
//import lombok.Getter;
//import lombok.Setter;
//import org.example.faceattendancesystem.enums.LeaveStatus;
//import org.example.faceattendancesystem.enums.LeaveType;
//import org.hibernate.annotations.CreationTimestamp;
//import org.hibernate.annotations.UpdateTimestamp;
//
//import java.time.LocalDate;
//import java.time.LocalDateTime;
//@Getter
//@Setter
//@Entity
//@Table(name = "leave_requests")
//public class LeaveRequest {
//    @Id
//    @GeneratedValue(strategy = GenerationType.IDENTITY)
//    private Long id;
//
//    @Column(name = "employee_code", nullable = false)
//    private String employeeCode;
//
//    @Column(name = "leave_date", nullable = false)
//    private LocalDate leaveDate;
//
//    @Enumerated(EnumType.STRING)
//    @Column(name = "leave_type", nullable = false)
//    private LeaveType leaveType;
//
//    @Enumerated(EnumType.STRING)
//    @Column(name = "status", nullable = false)
//    private LeaveStatus status = LeaveStatus.PENDING;
//
//    @Column(name = "reason")
//    private String reason;
//
//    @Column(name = "admin_note")
//    private String adminNote;
//
//    @CreationTimestamp
//    @Column(name = "created_at")
//    private LocalDateTime createdAt;
//
//    @UpdateTimestamp
//    @Column(name = "updated_at")
//    private LocalDateTime updatedAt;
//
//    // Getters and Setters...
//}