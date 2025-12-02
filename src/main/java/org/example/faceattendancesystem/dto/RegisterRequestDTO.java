package org.example.faceattendancesystem.dto;
import jakarta.persistence.Column;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.example.faceattendancesystem.entity.Users;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import jakarta.validation.constraints.Pattern;

@Setter
@Getter
@AllArgsConstructor
@NoArgsConstructor
public class RegisterRequestDTO {
    @NotBlank(message = "Số điện thoại không được để trống")
    @Size(max=11)
    @Column(unique = true)
    private String phoneNumber;
    @Email(message = "Email không hợp lệ")
    private String email;
    @NotBlank(message = "Fullname không được để trống")
    private String fullName;
    @Size(min = 8, message = "Mật khẩu phải ít nhất 8 ký tự")
    @Pattern(
            regexp = "^(?=.*[A-Z])(?=.*[a-z])(?=.*\\d).+$",
            message = "Password phải có ít nhất 1 chữ hoa, 1 chữ thường và 1 số"
    )
    private String password;
    private String levelName;             // Senior Developer, Intern... (hoặc levelCode)

    // Lương thỏa thuận – có thể để trống (Admin sẽ set sau nếu cần)
    private String negotiatedSalary;      // Ví dụ: "55000000" hoặc để trống
    private String positionName;
    private String departmentName;
    private String faceVectorBase64;
}
