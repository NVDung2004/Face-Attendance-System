package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.Users;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface DepartmentRepository extends JpaRepository<Department, Long> {
    Optional<Department> findByName(String name);
    Boolean existsByName(String name);
}

