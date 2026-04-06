package org.example.faceattendancesystem.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.example.faceattendancesystem.enums.Status;

@Data
@Builder
@AllArgsConstructor
@NoArgsConstructor
public class UpdateUserResponseDTO {
    private String userId;
    private String employeeCode;
    private String fullName;
    private String email;
    private String phoneNumber;
    private String departmentName;
    private String positionName;
    private String levelName;
    private Status status;
    private String message;
}
