package org.example.faceattendancesystem.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter
@Setter
@AllArgsConstructor
@NoArgsConstructor
public class PositionRequestDTO {

    @NotBlank(message = "Tên vị trí không được để trống")
    private String name;

    @NotNull(message = "ID phòng ban  không được để trống")
    // Dùng ID để tìm Department Entity (Khóa ngoại)
    private Long departmentId;

}