package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.JobLevel;
import org.example.faceattendancesystem.entity.Positions;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface JobLevelRepository extends JpaRepository<JobLevel, Long> {
    Optional<JobLevel> findByDepartmentAndPositionAndLevelNameIgnoreCase(
            Department department, Positions position, String levelName);

    List<JobLevel> findByDepartmentAndPosition(Department department, Positions position);
}