package org.example.faceattendancesystem.dto;

import lombok.Data;
import java.time.LocalDateTime;

@Data
public class UserProfileDTO {
    private String employeeCode;
    private String fullName;
    private String email;
    private String phoneNumber;
    private String role;
    private String status;
    private String department;
    private String position;
    private String jobLevel;
    private LocalDateTime createdAt;
}