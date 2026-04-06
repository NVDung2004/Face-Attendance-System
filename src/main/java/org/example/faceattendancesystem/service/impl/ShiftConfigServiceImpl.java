package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.entity.ShiftConfig;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.repository.ShiftConfigRepository;
import org.example.faceattendancesystem.service.ShiftConfigService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.cache.annotation.CacheEvict;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.cache.annotation.EnableCaching;
import org.springframework.stereotype.Service;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.Map;
import java.util.Optional;

@Service
@EnableCaching
public class ShiftConfigServiceImpl implements ShiftConfigService {
    private static final Logger logger = LoggerFactory.getLogger(ShiftConfigServiceImpl.class);

    @Autowired
    private ShiftConfigRepository shiftConfigRepository;

    @Override
    @CacheEvict(value = "shiftConfig", allEntries = true)
    public boolean setGlobalShiftTime(String startTime, String endTime) {
        logger.info("=== ShiftConfigServiceImpl.setGlobalShiftTime ===");

        try {
            LocalTime startLocalTime = LocalTime.parse(startTime);
            LocalTime endLocalTime = LocalTime.parse(endTime);

            logger.info("Parsed start time: {}", startLocalTime);
            logger.info("Parsed end time: {}", endLocalTime);

            // Tìm cấu hình hiện tại, nếu không có thì tạo mới
            ShiftConfig shiftConfig = shiftConfigRepository.findByShiftName("Morning")
                    .orElse(new ShiftConfig());

            logger.info("Found existing config: {}", shiftConfig.getId() != null);

            shiftConfig.setShiftName("Morning"); // Dùng tên ca mặc định
            shiftConfig.setStartTime(startLocalTime);
            shiftConfig.setEndTime(endLocalTime);
            shiftConfig.setUpdatedAt(LocalDateTime.now());

            if (shiftConfig.getCreatedAt() == null) {
                shiftConfig.setCreatedAt(LocalDateTime.now());
            }

            ShiftConfig saved = shiftConfigRepository.save(shiftConfig);
            logger.info(" Saved shift config ID: {} (Start: {}, End: {})",
                    saved.getId(), saved.getStartTime(), saved.getEndTime());

            return true;

        } catch (Exception e) {
            logger.error("Error in setGlobalShiftTime: {}", e.getMessage(), e);
            // Ném BusinessException để Controller bắt
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid time format or internal error during config save.");
        }
    }

    @Override
    public Map<String, String> getCurrentShiftTime() {
        try {
            Optional<ShiftConfig> shiftConfig = shiftConfigRepository.findByShiftName("Morning");

            if (shiftConfig.isPresent()) {
                ShiftConfig config = shiftConfig.get();
                return Map.of(
                        "startTime", config.getStartTime().toString(),
                        "endTime", config.getEndTime().toString(),
                        "shiftName", config.getShiftName(),
                        "updatedAt", config.getUpdatedAt().toString());
            } else {
                // Trả về giá trị mặc định nếu chưa có cấu hình nào trong DB
                return Map.of(
                        "startTime", "08:00",
                        "endTime", "17:00",
                        "shiftName", "Morning",
                        "updatedAt", "Default");
            }

        } catch (Exception e) {
            logger.error("Error getting current shift time: {}", e.getMessage(), e);
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Failed to get shift time");
        }
    }

    @Override
    @Cacheable(value = "shiftConfig", key = "'startTime'")
    public LocalTime getShiftStartTime() {
        logger.debug("👀 Cache MISS - Loading shift start time from DB");
        return shiftConfigRepository.findByShiftName("Morning")
                .map(ShiftConfig::getStartTime)
                .orElse(LocalTime.of(8, 30));
    }

    @Override
    @Cacheable(value = "shiftConfig", key = "'endTime'")
    public LocalTime getShiftEndTime() {
        logger.debug("👀 Cache MISS - Loading shift end time from DB");
        return shiftConfigRepository.findByShiftName("Morning")
                .map(ShiftConfig::getEndTime)
                .orElse(LocalTime.of(17, 30));
    }
}