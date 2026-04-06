package org.example.faceattendancesystem.controller;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import javax.sql.DataSource;
import java.sql.Connection;
import java.time.LocalDateTime;
import java.util.HashMap;
import java.util.Map;
import java.lang.management.ManagementFactory;


@Slf4j
// @RestController
// @RequestMapping("/actuator")
public class HealthController {

    @Autowired
    private DataSource dataSource;

    /**
     * Basic health check endpoint
     * GET /actuator/health
     */
    @GetMapping("/health")
    public ResponseEntity<Map<String, Object>> health() {
        Map<String, Object> health = new HashMap<>();
        
        try {
            health.put("status", "UP");
            health.put("timestamp", LocalDateTime.now().toString());
            health.put("application", "Face Attendance System");
            health.put("version", "2.0.0");
            
            // Check database connection
            Map<String, Object> database = checkDatabase();
            health.put("database", database);
            
            // Check memory
            Map<String, Object> memory = checkMemory();
            health.put("memory", memory);
            
            // Check disk space
            Map<String, Object> disk = checkDiskSpace();
            health.put("disk", disk);
            
            return ResponseEntity.ok(health);
            
        } catch (Exception e) {
            log.error("Health check failed: {}", e.getMessage(), e);
            health.put("status", "DOWN");
            health.put("error", e.getMessage());
            return ResponseEntity.status(503).body(health);
        }
    }

    /**
     * Detailed health check with performance metrics
     * GET /actuator/health/detailed
     */
    @GetMapping("/health/detailed")
    public ResponseEntity<Map<String, Object>> detailedHealth() {
        Map<String, Object> health = new HashMap<>();
        
        try {
            long startTime = System.currentTimeMillis();
            
            health.put("status", "UP");
            health.put("timestamp", LocalDateTime.now().toString());
            
            // Database health
            Map<String, Object> database = checkDatabase();
            health.put("database", database);
            
            // JVM Memory
            Map<String, Object> memory = checkMemory();
            health.put("memory", memory);
            
            // Thread info
            Map<String, Object> threads = checkThreads();
            health.put("threads", threads);
            
            // Disk space
            Map<String, Object> disk = checkDiskSpace();
            health.put("disk", disk);
            
            // System info
            Map<String, Object> system = getSystemInfo();
            health.put("system", system);
            
            long duration = System.currentTimeMillis() - startTime;
            health.put("healthCheckDuration", duration + "ms");
            
            return ResponseEntity.ok(health);
            
        } catch (Exception e) {
            log.error("Detailed health check failed: {}", e.getMessage(), e);
            health.put("status", "DOWN");
            health.put("error", e.getMessage());
            return ResponseEntity.status(503).body(health);
        }
    }

    /**
     * Check database connectivity
     */
    private Map<String, Object> checkDatabase() {
        Map<String, Object> db = new HashMap<>();
        long startTime = System.currentTimeMillis();
        
        try (Connection connection = dataSource.getConnection()) {
            boolean isValid = connection.isValid(5);
            long duration = System.currentTimeMillis() - startTime;
            
            db.put("status", isValid ? "UP" : "DOWN");
            db.put("connectionTime", duration + "ms");
            db.put("type", connection.getMetaData().getDatabaseProductName());
            db.put("version", connection.getMetaData().getDatabaseProductVersion());
            
        } catch (Exception e) {
            db.put("status", "DOWN");
            db.put("error", e.getMessage());
        }
        
        return db;
    }

    /**
     * Check JVM memory
     */
    private Map<String, Object> checkMemory() {
        Runtime runtime = Runtime.getRuntime();
        long maxMemory = runtime.maxMemory();
        long totalMemory = runtime.totalMemory();
        long freeMemory = runtime.freeMemory();
        long usedMemory = totalMemory - freeMemory;
        
        Map<String, Object> memory = new HashMap<>();
        memory.put("max", formatBytes(maxMemory));
        memory.put("total", formatBytes(totalMemory));
        memory.put("used", formatBytes(usedMemory));
        memory.put("free", formatBytes(freeMemory));
        memory.put("usagePercent", String.format("%.2f%%", (usedMemory * 100.0 / maxMemory)));
        
        return memory;
    }

    /**
     * Check thread information
     */
    private Map<String, Object> checkThreads() {
        Map<String, Object> threads = new HashMap<>();
        threads.put("count", Thread.activeCount());
        threads.put("peak", ManagementFactory.getThreadMXBean().getPeakThreadCount());
        threads.put("daemon", ManagementFactory.getThreadMXBean().getDaemonThreadCount());
        
        return threads;
    }

    /**
     * Check disk space
     */
    private Map<String, Object> checkDiskSpace() {
        java.io.File root = new java.io.File("/");
        
        Map<String, Object> disk = new HashMap<>();
        disk.put("total", formatBytes(root.getTotalSpace()));
        disk.put("free", formatBytes(root.getFreeSpace()));
        disk.put("usable", formatBytes(root.getUsableSpace()));
        disk.put("usagePercent", String.format("%.2f%%", 
            ((root.getTotalSpace() - root.getFreeSpace()) * 100.0 / root.getTotalSpace())));
        
        return disk;
    }

    /**
     * Get system information
     */
    private Map<String, Object> getSystemInfo() {
        Map<String, Object> system = new HashMap<>();
        system.put("os", System.getProperty("os.name"));
        system.put("osVersion", System.getProperty("os.version"));
        system.put("javaVersion", System.getProperty("java.version"));
        system.put("processors", Runtime.getRuntime().availableProcessors());
        
        return system;
    }

    /**
     * Format bytes to human-readable format
     */
    private String formatBytes(long bytes) {
        if (bytes < 1024) return bytes + " B";
        int exp = (int) (Math.log(bytes) / Math.log(1024));
        char pre = "KMGTPE".charAt(exp - 1);
        return String.format("%.2f %sB", bytes / Math.pow(1024, exp), pre);
    }
}