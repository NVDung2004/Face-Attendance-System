package org.example.faceattendancesystem.service;

import org.example.faceattendancesystem.entity.AuditLog;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;

import java.time.LocalDateTime;
import java.util.List;

public interface AuditLogService {
    
    /**
     * Ghi log audit cho hành động của Admin
     */
    void logAction(String action, String performedBy, String targetEntity, 
                   String targetId, String oldValue, String newValue, String reason);
    
    /**
     * Ghi log với IP address
     */
    void logActionWithIp(String action, String performedBy, String targetEntity, 
                         String targetId, String oldValue, String newValue, 
                         String reason, String ipAddress);
    
    /**
     * Lấy tất cả audit logs với pagination
     */
    Page<AuditLog> getAllAuditLogs(Pageable pageable);
    
    /**
     * Lấy audit logs của một admin
     */
    List<AuditLog> getAuditLogsByPerformer(String performedBy);
    
    /**
     * Lấy audit logs trong khoảng thời gian
     */
    List<AuditLog> getAuditLogsByDateRange(LocalDateTime start, LocalDateTime end);
    
    /**
     * Lấy audit logs cho một entity cụ thể
     */
    List<AuditLog> getAuditLogsForEntity(String targetEntity, String targetId);
}
