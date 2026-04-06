package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.dto.UserProfileDTO;
import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.AttendanceStatus;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.repository.AttendanceLogRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.ProfileService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.YearMonth;
import java.util.*;
import java.util.stream.Collectors;

@Service
public class ProfileServiceImpl implements ProfileService {

    @Autowired
    private UsersRepository usersRepository;

    @Autowired
    private AttendanceLogRepository attendanceLogRepository;

    @Override
    public UserProfileDTO getUserProfile(String employeeCode) {
        Users user = usersRepository.findByEmployeeCode(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED));

        UserProfileDTO dto = new UserProfileDTO();
        dto.setEmployeeCode(user.getEmployeeCode());
        dto.setFullName(user.getFullName());
        dto.setEmail(user.getEmail());
        dto.setPhoneNumber(user.getPhoneNumber());
        dto.setRole(user.getRole().name());
        dto.setStatus(user.getStatus().name());

        // Position + Department
        if (user.getPosition() != null) {
            dto.setPosition(user.getPosition().getName());
            if (user.getPosition().getDepartment() != null) {
                dto.setDepartment(user.getPosition().getDepartment().getName());
            }
        }

        // Job Level
        if (user.getJobLevel() != null) {
            dto.setJobLevel(user.getJobLevel().getLevelName());
        }

        dto.setCreatedAt(user.getCreatedAt());

        return dto;
    }

    @Override
    public Map<String, Object> getTodayAttendanceStatus(String employeeCode, LocalDate date) {
        Users user = usersRepository.findByEmployeeCode(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED));

        List<AttendanceLog> logs = attendanceLogRepository.findByUserAndWorkDate(user, date);

        Map<String, Object> result = new HashMap<>();
        result.put("date", date);
        result.put("hasAttendance", !logs.isEmpty());

        if (!logs.isEmpty()) {
            AttendanceLog log = logs.get(0);

            result.put("checkInTime", log.getCheckInTime());
            result.put("checkOutTime", log.getCheckOutTime());
            result.put("status", log.getAttendanceStatus().name());
            result.put("statusDisplay", log.getAttendanceStatus().getDisplayName());
            result.put("totalWorkingMinutes", log.getTotalWorkingMinutes());
            result.put("otMinutes", log.getOtMinutes());
            result.put("isOverridden", log.isOverridden());
            result.put("note", log.getNote());

            // Tính % hoàn thành công việc
            int totalMinutes = log.getTotalWorkingMinutes() != null ? log.getTotalWorkingMinutes() : 0;
            double workPercent = Math.min((totalMinutes / 480.0) * 100, 100); // 480 = 8 tiếng
            result.put("workPercentage", Math.round(workPercent));

            // Check status color
            String statusColor = switch (log.getAttendanceStatus()) {
                case ON_TIME, FULL_TIME -> "green";
                case LATE, EARLY_LEAVE -> "orange";
                case LATE_EARLY_LEAVE, ABSENT -> "red";
                default -> "gray";
            };
            result.put("statusColor", statusColor);

        } else {
            result.put("status", "NOT_YET");
            result.put("statusDisplay", "Chưa chấm công");
            result.put("statusColor", "gray");
            result.put("workPercentage", 0);
        }

        return result;
    }

    @Override
    public Map<String, Object> getMonthlyAttendanceHistory(String employeeCode, int month, int year) {
        Users user = usersRepository.findByEmployeeCode(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED));

        LocalDateTime startOfMonth = LocalDate.of(year, month, 1).atStartOfDay();
        YearMonth yearMonth = YearMonth.of(year, month);
        LocalDateTime endOfMonth = yearMonth.atEndOfMonth().atTime(23, 59, 59);

        List<AttendanceLog> logs = attendanceLogRepository.findByUserAndCheckInTimeBetween(
                user, startOfMonth, endOfMonth
        );

        // Group by date
        Map<LocalDate, AttendanceLog> logsByDate = logs.stream()
                .collect(Collectors.toMap(
                        AttendanceLog::getWorkDate,
                        log -> log,
                        (existing, replacement) -> existing // Nếu trùng ngày, giữ log đầu tiên
                ));

        // Build calendar data (1-31)
        List<Map<String, Object>> calendar = new ArrayList<>();
        for (int day = 1; day <= yearMonth.lengthOfMonth(); day++) {
            LocalDate date = LocalDate.of(year, month, day);
            Map<String, Object> dayData = new HashMap<>();
            dayData.put("date", date);
            dayData.put("day", day);
            dayData.put("dayOfWeek", date.getDayOfWeek().name());

            if (logsByDate.containsKey(date)) {
                AttendanceLog log = logsByDate.get(date);
                dayData.put("hasAttendance", true);
                dayData.put("status", log.getAttendanceStatus().name());
                dayData.put("checkInTime", log.getCheckInTime());
                dayData.put("checkOutTime", log.getCheckOutTime());
            } else {
                dayData.put("hasAttendance", false);
                dayData.put("status", "ABSENT");
            }

            calendar.add(dayData);
        }

        Map<String, Object> result = new HashMap<>();
        result.put("month", month);
        result.put("year", year);
        result.put("calendar", calendar);
        result.put("totalDays", yearMonth.lengthOfMonth());
        result.put("attendedDays", logs.size());

        return result;
    }

    @Override
    public Map<String, Object> getMonthlyStatistics(String employeeCode) {
        Users user = usersRepository.findByEmployeeCode(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED));

        LocalDate now = LocalDate.now();
        LocalDateTime startOfMonth = now.withDayOfMonth(1).atStartOfDay();
        LocalDateTime endOfMonth = now.withDayOfMonth(now.lengthOfMonth()).atTime(23, 59, 59);

        List<AttendanceLog> logs = attendanceLogRepository.findByUserAndCheckInTimeBetween(
                user, startOfMonth, endOfMonth
        );

        // Thống kê
        long totalDays = logs.size();
        long onTimeDays = logs.stream()
                .filter(log -> log.getAttendanceStatus() == AttendanceStatus.ON_TIME ||
                        log.getAttendanceStatus() == AttendanceStatus.FULL_TIME)
                .count();
        long lateDays = logs.stream()
                .filter(log -> log.getAttendanceStatus() == AttendanceStatus.LATE ||
                        log.getAttendanceStatus() == AttendanceStatus.LATE_EARLY_LEAVE)
                .count();
        long earlyLeaveDays = logs.stream()
                .filter(log -> log.getAttendanceStatus() == AttendanceStatus.EARLY_LEAVE ||
                        log.getAttendanceStatus() == AttendanceStatus.LATE_EARLY_LEAVE)
                .count();

        int totalOtMinutes = logs.stream()
                .mapToInt(log -> log.getOtMinutes() != null ? log.getOtMinutes() : 0)
                .sum();

        Map<String, Object> stats = new HashMap<>();
        stats.put("month", now.getMonthValue());
        stats.put("year", now.getYear());
        stats.put("totalDays", totalDays);
        stats.put("onTimeDays", onTimeDays);
        stats.put("lateDays", lateDays);
        stats.put("earlyLeaveDays", earlyLeaveDays);
        stats.put("totalOtHours", totalOtMinutes / 60.0);

        // Tính % performance
        double performance = totalDays > 0 ? (onTimeDays * 100.0 / totalDays) : 0;
        stats.put("performancePercent", Math.round(performance));

        return stats;
    }
}