package org.example.faceattendancesystem.dto;
import jakarta.validation.constraints.NotBlank;
import lombok.Getter;
import lombok.Setter;
@Getter
@Setter
public class AttendanceRequestDTO {
//    @NotBlank(message = "Mã nhân viên (employeeCode) không được để trống")
    private String employeeCode;
    @NotBlank(message = "Dữ liệu khuôn mặt không được để trống")
    private String faceVectorBase64;

    // Thêm trường chỉ định loại thao tác (IN/OUT)
    // Trường này giúp một API endpoint có thể xử lý cả Check-in và Check-out
//    @NotBlank(message = "Loại thao tác (Check-in/Check-out) không được để trống")
    private String operationType;


}
