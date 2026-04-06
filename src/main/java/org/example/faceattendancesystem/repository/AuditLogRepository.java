package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.AuditLog;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface AuditLogRepository extends JpaRepository<AuditLog, Long> {
    
    /**
     * Tìm audit logs theo performer (Admin)
     */
    List<AuditLog> findByPerformedBy(String performedBy);
    
    /**
     * Tìm audit logs theo action type
     */
    List<AuditLog> findByAction(String action);
    
    /**
     * Tìm audit logs trong khoảng thời gian
     */
    List<AuditLog> findByTimestampBetween(LocalDateTime start, LocalDateTime end);
    
    /**
     * Tìm audit logs cho một entity cụ thể
     */
    List<AuditLog> findByTargetEntityAndTargetId(String targetEntity, String targetId);
    
    /**
     * Lấy tất cả audit logs với pagination
     */
    Page<AuditLog> findAllByOrderByTimestampDesc(Pageable pageable);
    
    /**
     * Tìm audit logs của một admin với pagination
     */
    Page<AuditLog> findByPerformedByOrderByTimestampDesc(String performedBy, Pageable pageable);
}
