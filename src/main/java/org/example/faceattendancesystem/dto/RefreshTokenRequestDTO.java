package org.example.faceattendancesystem.dto;

import jakarta.validation.constraints.NotBlank;
import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class RefreshTokenRequestDTO {
    @NotBlank(message = "Refresh Token không được để trống")
    private String refreshToken;
}