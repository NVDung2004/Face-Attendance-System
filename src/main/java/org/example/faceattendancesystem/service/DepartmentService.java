package org.example.faceattendancesystem.service;


import org.example.faceattendancesystem.entity.Department;

import java.util.List;
import java.util.Optional;

public interface DepartmentService {

    // Lấy danh sách tất cả phòng ban
    List<Department> getAllDepartments();

    // Tìm phòng ban theo ID
    Optional<Department> getDepartmentById(Long id);

    // Tìm phòng ban theo tên
    Optional<Department> getDepartmentByName(String name);

    // Tạo mới phòng ban
    Department createDepartment(Department department);

    // Cập nhật phòng ban
    Department updateDepartment(Long id, Department department);

    // Xóa phòng ban
    void deleteDepartment(Long id);

    // Kiểm tra tồn tại phòng ban theo ID
    boolean existsById(Long id);

    // Kiểm tra tồn tại phòng ban theo tên
    boolean existsByName(String name);
}
