package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.LoginResponeDTO;
import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.Positions;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.Role;
import org.example.faceattendancesystem.enums.Status;
import org.springframework.beans.factory.annotation.Autowired;

import java.util.Optional;

public class UserMapper {
    public static LoginResponeDTO toLoginResponseDTO(Users user, String token) {// khai báo kiểu statc để gọi mapper
                                                                                // bằng class.method cho nhanh
        // Enum trong DTO luôn

        LoginResponeDTO dto = new LoginResponeDTO();// khởi tạo objects;
        // dto.setUserId(user.getUser_id()); //gọi method set để copy dữ liệu từ entity
        // sang DTO để trả về client hoặc xử lý tiếp

        dto.setEmail(user.getEmail());
        dto.setRole(user.getRole().name());
        dto.setStatus(user.getStatus() == Status.ACTIVATED);
        dto.setFullName(user.getFullName());
        dto.setEmployeeCode(user.getEmployeeCode());
        dto.setToken(token);
        // if (user.getPosition() != null) {
        // dto.setPosition(user.getPosition().getName());

        // if (user.getPosition().getDepartment() != null) {
        // dto.setDepartment(user.getPosition().getDepartment().getName());
        // } else {
        // dto.setDepartment("Unknown Department");
        // }
        // } else {
        // dto.setPosition("Employee");
        // dto.setDepartment("Unknown Department");
        // }
        // Dùng Optional thay vì if-else lồng nhau
        dto.setPosition(Optional.ofNullable(user.getPosition())
                .map(Positions::getName)
                .orElse("N/A"));

        dto.setDepartment(Optional.ofNullable(user.getPosition())
                .map(Positions::getDepartment)
                .map(Department::getName)
                .orElse("N/A"));
        return dto;

    }
}
