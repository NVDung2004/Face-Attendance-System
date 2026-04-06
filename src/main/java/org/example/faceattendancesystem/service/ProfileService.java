package org.example.faceattendancesystem.service;

import org.example.faceattendancesystem.dto.UserProfileDTO;
import java.time.LocalDate;
import java.util.Map;

public interface ProfileService {

    UserProfileDTO getUserProfile(String employeeCode);


    Map<String, Object> getTodayAttendanceStatus(String employeeCode, LocalDate date);


    Map<String, Object> getMonthlyAttendanceHistory(String employeeCode, int month, int year);


    Map<String, Object> getMonthlyStatistics(String employeeCode);
}