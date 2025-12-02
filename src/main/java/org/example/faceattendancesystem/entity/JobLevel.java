// File: src/main/java/org/example/faceattendancesystem/entity/JobLevel.java
package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.*;
import java.math.BigDecimal;
import java.time.LocalDateTime;

@Getter @Setter
@NoArgsConstructor @AllArgsConstructor
@Entity
@Table(name = "job_levels")
public class JobLevel {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "department_id", nullable = false)
    private Department department;

    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "position_id", nullable = false)
    private Positions position;

    @Column(name = "level_name", nullable = false)
    private String levelName;           // Intern, Junior, Senior...

    @Column(name = "base_salary", nullable = false)
    private BigDecimal baseSalary;      // Lương khung

    @Column(name = "hourly_rate")
    private BigDecimal hourlyRate;

    @Column(name = "is_active", nullable = false)
    private boolean isActive = true;

    @Column(name = "created_at")
    private LocalDateTime createdAt = LocalDateTime.now();
}