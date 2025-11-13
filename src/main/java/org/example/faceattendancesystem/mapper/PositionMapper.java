package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.PositionRequestDTO;
import org.example.faceattendancesystem.dto.PositionResponseDTO;
import org.example.faceattendancesystem.entity.Positions;

import javax.swing.text.Position;

public class PositionMapper {
    public static PositionResponseDTO toResponseDTO (Positions position){
            PositionResponseDTO dto = new PositionResponseDTO();
            dto.setPositionId(position.getPositionId());
            dto.setDepartmentId(position.getDepartment().getDepartmentId());
            dto.setName(position.getName());
            dto.setDepartmentName(position.getDepartment().getName());
            return dto;
    }
}
