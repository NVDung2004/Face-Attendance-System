package org.example.faceattendancesystem.dto;

import jakarta.validation.constraints.NotBlank;
import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class FaceRegisterRequestDTO {

    @NotBlank(message = "Mã nhân viên (employeeCode) không được để trống")
    private String employeeCode;

    @NotBlank(message = "Dữ liệu khuôn mặt không được để trống")
    private String faceVectorBase64;
    private String upperFaceVector;


}