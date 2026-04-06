package org.example.faceattendancesystem.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@Builder
@AllArgsConstructor
@NoArgsConstructor
public class UpdateUserDTO {
    private String fullName;
    private String email;
    private String phoneNumber;
    private String positionName;      // Tên vị trí
    private String departmentName;    // Tên phòng ban
    private String levelName;         // Cấp bậc (nếu có)
}
