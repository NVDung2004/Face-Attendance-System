package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.ShiftConfig;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface ShiftConfigRepository extends JpaRepository<ShiftConfig, Long> {

    // Find by shift name
    Optional<ShiftConfig> findByShiftName(String shiftName);

    // Find first by order by updated at desc
    Optional<ShiftConfig> findFirstByOrderByUpdatedAtDesc();

    // Check if any shift config exists
    boolean existsBy();

    // Custom query to get current shift config
    @Query("SELECT s FROM ShiftConfig s ORDER BY s.updatedAt DESC LIMIT 1")
    Optional<ShiftConfig> getCurrentShiftConfig();

    // Find active shift (assuming there's an active field)
    @Query("SELECT s FROM ShiftConfig s WHERE s.shiftName = 'Morning' ORDER BY s.updatedAt DESC LIMIT 1")
    Optional<ShiftConfig> findActiveShift();

}