package org.example.faceattendancesystem.repository;

import jakarta.transaction.Transactional;
import org.example.faceattendancesystem.entity.AttendanceOverride;
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.enums.AttendanceOverrideType;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;
import org.springframework.data.jpa.repository.Modifying;

import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import java.util.List;
import java.util.Optional;

@Repository
public interface AttendanceOverrideRepository extends JpaRepository<AttendanceOverride, Long> {

    // Find by attendance log
    List<AttendanceOverride> findByAttendanceLogOrderByCreatedAtDesc(AttendanceLog attendanceLog);

    // Find by override type
    List<AttendanceOverride> findByOverrideTypeOrderByCreatedAtDesc(AttendanceOverrideType overrideType);

    // Find by applied by
    List<AttendanceOverride> findByAppliedByOrderByCreatedAtDesc(String appliedBy);

    // Find latest override for attendance log
    Optional<AttendanceOverride> findFirstByAttendanceLogOrderByCreatedAtDesc(AttendanceLog attendanceLog);

    // Check if override exists for attendance log
    boolean existsByAttendanceLog(AttendanceLog attendanceLog);

    // Count overrides by type
    long countByOverrideType(AttendanceOverrideType overrideType);
    void deleteByAttendanceLog(AttendanceLog attendanceLog);
    @Transactional
    @Modifying
    @Query("DELETE FROM AttendanceOverride o WHERE o.attendanceLog.attendance_log_id  = :attendanceLogId")
    void deleteByAttendanceLogId(@Param("attendanceLogId") Long attendanceLogId);
}