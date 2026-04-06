package org.example.faceattendancesystem.service;

import java.time.LocalTime;
import java.util.Map;

public interface ShiftConfigService {

    boolean setGlobalShiftTime(String startTime, String endTime);

    Map<String, String> getCurrentShiftTime();

    LocalTime getShiftStartTime();

    LocalTime getShiftEndTime();
}