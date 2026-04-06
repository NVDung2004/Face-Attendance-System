package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.UserManagementDTO;
import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.FaceVector;
import org.example.faceattendancesystem.entity.Positions;
import org.example.faceattendancesystem.entity.Users;

import java.util.Optional;
import java.util.List;

public class UserManagementMapper {

    public static UserManagementDTO toDTO(Users user) {
        if (user == null) return null;

        UserManagementDTO dto = new UserManagementDTO();

        // 1. Map thông tin cơ bản
        dto.setUserId(user.getUserId());
        dto.setEmployeeCode(user.getEmployeeCode());
        dto.setFullName(user.getFullName());
        dto.setEmail(user.getEmail());
        dto.setPhoneNumber(user.getPhoneNumber());
        dto.setStatus(user.getStatus());

        // 2. Map Position & Department (Null-safe)
        dto.setPositionName(Optional.ofNullable(user.getPosition())
                .map(Positions::getName)
                .orElse("N/A"));

        dto.setDepartmentName(Optional.ofNullable(user.getPosition())
                .map(Positions::getDepartment)
                .map(Department::getName)
                .orElse("N/A"));

        // 3.  LOGIC MỚI: Kiểm tra List<FaceVector>
        boolean registered = false;
        boolean maskSupport = false;

        List<FaceVector> vectors = user.getFaceVectors(); // Lấy danh sách vector

        // Nếu danh sách không null và có ít nhất 1 phần tử
        if (vectors != null && !vectors.isEmpty()) {
            registered = true;

            // Kiểm tra xem vector mới nhất có hỗ trợ Mask không
            // (Giả sử lấy phần tử đầu tiên hoặc duyệt list)
            FaceVector latestVector = vectors.get(0);
            if (Boolean.TRUE.equals(latestVector.getHasMaskSupport())) {
                maskSupport = true;
            }
        }

        dto.setFaceRegistered(registered);
        dto.setHasMaskSupport(maskSupport);

        return dto;
    }
}