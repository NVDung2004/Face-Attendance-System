package org.example.faceattendancesystem.dto;
import lombok.Getter;
import lombok.Setter;

@Setter
@Getter
public class LoginResponeDTO {
    private String email;
    private String role;
    private Boolean status;
    private String fullName;
    private String employeeCode;
    private String token;
    private String refreshToken;
    private String department;
    private String position;
}
