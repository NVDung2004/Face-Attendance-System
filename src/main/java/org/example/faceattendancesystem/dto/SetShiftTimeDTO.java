package org.example.faceattendancesystem.dto;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class SetShiftTimeDTO {

    @NotNull(message = "Start time is required")
    @Pattern(regexp = "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$", message = "Invalid time format. Use HH:MM")
    private String startTime;

    @NotNull(message = "End time is required")
    @Pattern(regexp = "^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$", message = "Invalid time format. Use HH:MM")
    private String endTime;

    private String shiftName;
    private String updatedBy;


}