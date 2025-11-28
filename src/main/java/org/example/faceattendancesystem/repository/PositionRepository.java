package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.Positions;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;
import java.util.Set;

public interface PositionRepository extends JpaRepository<Positions, Long> {
    //tìm theo tên position
    Optional<Positions> findByName(String name);
    //Kiểm tra tồn tại position theo ID
    boolean existsById(Long id);
    // Kiểm tra tồn tại position theo tên
    boolean existsByName(String name);
    boolean existsByNameAndDepartment_DepartmentId(String name, Long departmentId);
    boolean existsByNameAndDepartment(String name, Department department);
}
