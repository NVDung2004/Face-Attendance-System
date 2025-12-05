package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.PayrollAdjustment;
import org.springframework.data.jpa.repository.JpaRepository;

public interface PayrollAdjustmentRepository extends JpaRepository<PayrollAdjustment, Long> {
    PayrollAdjustment findByEmployeeCodeAndMonthAndYear(
            String employeeCode,
            int month,
            int year
    );
}
