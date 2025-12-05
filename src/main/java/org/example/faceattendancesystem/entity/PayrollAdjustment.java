//package org.example.faceattendancesystem.entity;
//
//import jakarta.persistence.*;
//import lombok.Data;
//
//import java.math.BigDecimal;
//import java.time.LocalDateTime;
//
//@Data
//@Entity
//public class PayrollAdjustment {
//
//    @Id
//    @GeneratedValue(strategy = GenerationType.IDENTITY)
//    private Long id;
//
//    private String employeeCode;
//
//    private int month;
//    private int year;
//
//    @Column(name = "adjustment_amount", precision = 15, scale = 2)
//    private BigDecimal adjustmentAmount; // THAY Long → BigDecimal
//    private String reason;
//
//    @Column(name = "created_at", updatable = false)
//    private LocalDateTime createdAt = LocalDateTime.now();
//}
