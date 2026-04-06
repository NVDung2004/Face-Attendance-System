package org.example.faceattendancesystem.service.impl;

import com.fasterxml.jackson.databind.ObjectMapper;
import lombok.extern.slf4j.Slf4j;
import org.example.faceattendancesystem.entity.AuditLog;
import org.example.faceattendancesystem.repository.AuditLogRepository;
import org.example.faceattendancesystem.service.AuditLogService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.scheduling.annotation.Async;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.List;

@Slf4j
@Service
public class AuditLogServiceImpl implements AuditLogService {

    @Autowired
    private AuditLogRepository auditLogRepository;

    private final ObjectMapper objectMapper = new ObjectMapper();

    @Override
    @Async
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void logAction(String action, String performedBy, String targetEntity,
                          String targetId, String oldValue, String newValue, String reason) {
        logActionWithIp(action, performedBy, targetEntity, targetId, 
                        oldValue, newValue, reason, null);
    }

    @Override
    @Async
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void logActionWithIp(String action, String performedBy, String targetEntity,
                                String targetId, String oldValue, String newValue,
                                String reason, String ipAddress) {
        try {
            AuditLog auditLog = AuditLog.builder()
                    .action(action)
                    .performedBy(performedBy)
                    .targetEntity(targetEntity)
                    .targetId(targetId)
                    .oldValue(oldValue)
                    .newValue(newValue)
                    .reason(reason)
                    .ipAddress(ipAddress)
                    .timestamp(LocalDateTime.now())
                    .status("SUCCESS")
                    .build();

            auditLogRepository.save(auditLog);
            
            log.info("📝 AUDIT LOG: {} | Performer: {} | Entity: {} | ID: {}", 
                     action, performedBy, targetEntity, targetId);
                     
        } catch (Exception e) {
            log.error(" Failed to save audit log: {}", e.getMessage(), e);
            // Không throw exception để không làm gián đoạn business logic chính
        }
    }

    @Override
    public Page<AuditLog> getAllAuditLogs(Pageable pageable) {
        return auditLogRepository.findAllByOrderByTimestampDesc(pageable);
    }

    @Override
    public List<AuditLog> getAuditLogsByPerformer(String performedBy) {
        return auditLogRepository.findByPerformedBy(performedBy);
    }

    @Override
    public List<AuditLog> getAuditLogsByDateRange(LocalDateTime start, LocalDateTime end) {
        return auditLogRepository.findByTimestampBetween(start, end);
    }

    @Override
    public List<AuditLog> getAuditLogsForEntity(String targetEntity, String targetId) {
        return auditLogRepository.findByTargetEntityAndTargetId(targetEntity, targetId);
    }
    
    /**
     * Helper method to convert object to JSON string
     */
    public String toJson(Object obj) {
        try {
            return objectMapper.writeValueAsString(obj);
        } catch (Exception e) {
            log.warn("Failed to convert object to JSON: {}", e.getMessage());
            return obj != null ? obj.toString() : null;
        }
    }
}
