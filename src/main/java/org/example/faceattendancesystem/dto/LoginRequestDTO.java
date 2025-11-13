package org.example.faceattendancesystem.dto;
import jakarta.persistence.Column;
import jakarta.validation.constraints.NotBlank;
import org.example.faceattendancesystem.entity.Users;


import lombok.Getter;
import lombok.Setter;

@Getter
@Setter
public class LoginRequestDTO {
    @NotBlank(message = "Login ID không được để trống")
    private String loginId;// đặt tên biến vậy để gọn trong việc thay vì phải khai báo thêm biến trong request // email / username / phone
    @NotBlank(message = "Password không được để trống")
    private String password;

}
