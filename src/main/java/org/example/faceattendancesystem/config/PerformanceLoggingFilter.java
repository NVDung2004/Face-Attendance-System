package org.example.faceattendancesystem.config;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import org.springframework.web.util.ContentCachingRequestWrapper;
import org.springframework.web.util.ContentCachingResponseWrapper;

import java.io.IOException;
import java.time.LocalDateTime;

/**
 * Filter để log performance metrics cho mỗi HTTP request
 * Ghi lại: Method, URI, Duration, Status Code, Client IP
 * 
 * DISABLED FOR DEMO: Log format mới chưa có trong tài liệu
 * Bỏ comment @Component để enable lại
 */
@Slf4j
// @Component
public class PerformanceLoggingFilter extends OncePerRequestFilter {

    private static final int MAX_PAYLOAD_LENGTH = 1000; // Giới hạn log payload

    @Override
    protected void doFilterInternal(HttpServletRequest request, 
                                    HttpServletResponse response, 
                                    FilterChain filterChain) throws ServletException, IOException {
        
        // Skip logging for static resources
        String uri = request.getRequestURI();
        if (uri.contains("/css/") || uri.contains("/js/") || uri.contains("/images/")) {
            filterChain.doFilter(request, response);
            return;
        }

        long startTime = System.currentTimeMillis();
        String method = request.getMethod();
        String clientIp = getClientIP(request);
        
        // Wrap request/response để có thể đọc body nhiều lần
        ContentCachingRequestWrapper wrappedRequest = new ContentCachingRequestWrapper(request);
        ContentCachingResponseWrapper wrappedResponse = new ContentCachingResponseWrapper(response);

        try {
            // Log request
            log.info("→ {} {} | IP: {} | Time: {}", 
                     method, uri, clientIp, LocalDateTime.now());
            
            // Continue filter chain
            filterChain.doFilter(wrappedRequest, wrappedResponse);
            
        } finally {
            long duration = System.currentTimeMillis() - startTime;
            int status = wrappedResponse.getStatus();
            
            // Determine log level based on status code and duration
            String statusEmoji = getStatusEmoji(status);
            String perfEmoji = duration > 1000 ? "" : duration > 500 ? "" : "";
            
            log.info("{} {} {} {} | Status: {} | {}ms {} | IP: {}", 
                     statusEmoji, perfEmoji, method, uri, 
                     status, duration, 
                     duration > 1000 ? "SLOW" : "", 
                     clientIp);
            
            // Cảnh báo nếu request quá chậm
            if (duration > 2000) {
                log.warn(" SLOW REQUEST DETECTED: {} {} took {}ms", 
                         method, uri, duration);
            }
            
            // Copy response body (quan trọng!)
            wrappedResponse.copyBodyToResponse();
        }
    }

    /**
     * Lấy IP thật của client (xử lý cả reverse proxy)
     */
    private String getClientIP(HttpServletRequest request) {
        String xForwardedFor = request.getHeader("X-Forwarded-For");
        if (xForwardedFor != null && !xForwardedFor.isEmpty()) {
            return xForwardedFor.split(",")[0].trim();
        }
        
        String xRealIp = request.getHeader("X-Real-IP");
        if (xRealIp != null && !xRealIp.isEmpty()) {
            return xRealIp;
        }
        
        return request.getRemoteAddr();
    }

    /**
     * Emoji theo status code
     */
    private String getStatusEmoji(int status) {
        if (status >= 200 && status < 300) return "";
        if (status >= 300 && status < 400) return "↩️";
        if (status >= 400 && status < 500) return "";
        if (status >= 500) return "";
        return "❓";
    }
}
