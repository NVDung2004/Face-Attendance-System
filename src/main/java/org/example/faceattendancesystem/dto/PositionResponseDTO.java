package org.example.faceattendancesystem.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter
@Setter
@AllArgsConstructor
@NoArgsConstructor
public class PositionResponseDTO {
    private Long positionId;
    private String name;
    private Long departmentId;
    private String departmentName;
}