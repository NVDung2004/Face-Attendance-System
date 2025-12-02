package org.example.faceattendancesystem.dto;
import org.example.faceattendancesystem.entity.Users;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter
@Setter
@AllArgsConstructor
@NoArgsConstructor
public class RegisterResponeDTO {
    private String fullName;
    private String email;
    private String phoneNumber;
    private Long positionId;
    private String positionName;
    private Long departmentId;
    private String departmentName;
    private String role; // mapper set user.getRole().name()
    private Boolean status;
    private String employeeCode;
    private String levelName;          // Cấp bậc
    private String negotiatedSalary;    // Lương (có thể null)
}
