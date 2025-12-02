package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.RegisterResponeDTO;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.Status;

public class RegisterMapper {

    public static RegisterResponeDTO toRegisterResponseDTO(Users user) {

        RegisterResponeDTO dto = new RegisterResponeDTO();

        dto.setFullName(user.getFullName());

        dto.setEmail(user.getEmail());
        dto.setEmployeeCode(user.getEmployeeCode());
        dto.setPositionId(user.getPosition().getPositionId());
        dto.setPositionName(user.getPosition().getName());
        dto.setDepartmentId(user.getPosition().getDepartment().getDepartmentId());
        dto.setDepartmentName(user.getPosition().getDepartment().getName());
        dto.setPhoneNumber(user.getPhoneNumber());
        dto.setRole(user.getRole().name());
        dto.setStatus(user.getStatus() == Status.ACTIVATED);
        if (user.getJobLevel() != null) {
            dto.setLevelName(user.getJobLevel().getLevelName());
        }

        // Thêm negotiatedSalary nếu có
        if (user.getNegotiatedSalary() != null) {
            dto.setNegotiatedSalary(user.getNegotiatedSalary().toPlainString());
        }
        return dto;
    }
}

