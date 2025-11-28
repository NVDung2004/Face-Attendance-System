package org.example.faceattendancesystem.controller;


import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.DepartmentService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/departments")
public class DepartmentController {
    @Autowired
    private DepartmentService departmentService;
    @Autowired
    private UsersRepository usersRepository;
    @Autowired
    private DepartmentRepository departmentRepository;
    // Lấy tất cả phòng ban
    @GetMapping
    public ResponseEntity<List<Department>> getAllDepartments() {
        List<Department> departments = departmentService.getAllDepartments();
        if (departments.isEmpty()) {
            throw new BusinessException(ErrorCode.LIST_EMPTY);
        }
        return ResponseEntity.ok(departments);
    }

    // Lấy phòng ban theo ID
    @GetMapping("/{id}")
    @PreAuthorize("hasAnyRole('ADMIN','EMPLOYEE')")
    public ResponseEntity<Department> getDepartmentById(@PathVariable Long id) {
        Department department = departmentService.getDepartmentById(id)
                .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND));
        return ResponseEntity.ok(department);
    }

    // Tạo mới phòng ban
    @PostMapping
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Department> createDepartment(@RequestBody Department department) {
        Department created = departmentService.createDepartment(department);
        return ResponseEntity.ok(created);
    }

    // Cập nhật phòng ban
    @PutMapping("/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Department> updateDepartment(@PathVariable Long id, @RequestBody Department department) {
        Department updated = departmentService.updateDepartment(id, department);
        return ResponseEntity.ok(updated);
    }

    // Xóa phòng ban
    @DeleteMapping("/{id}")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Void> deleteDepartment(@PathVariable Long id) {
        departmentService.deleteDepartment(id);
        return ResponseEntity.noContent().build();
    }

    @PostMapping("/{deptId}/set-lead")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<String> setDepartmentLeadByCode(
            @PathVariable Long deptId,
            @RequestBody Map<String, String> request) {  // hoặc tạo DTO

        String employeeCode = request.get("employeeCode");

        Department department = departmentRepository.findById(deptId)
                .orElseThrow(() -> new BusinessException(ErrorCode.NOT_FOUND, "Không tìm thấy phòng ban"));

        Users leadUser = usersRepository.findByEmployeeCode(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                        "Không tìm thấy nhân viên với mã: " + employeeCode));

        // Kiểm tra nhân viên có thuộc phòng ban không
        if (leadUser.getPosition() == null
                || leadUser.getPosition().getDepartment() == null
                || !leadUser.getPosition().getDepartment().getDepartmentId().equals(deptId)) {
            throw new BusinessException(ErrorCode.BAD_REQUEST,
                    "Nhân viên " + leadUser.getFullName() + " không thuộc phòng ban này!");
        }

        department.setLeadEmployeeCode(employeeCode);  // ← LƯU MÃ NHÂN VIÊN
        departmentRepository.save(department);

        return ResponseEntity.ok(
                "ĐÃ GÁN THÀNH CÔNG!\n" +
                        "Trưởng phòng ban '" + department.getName() + "' là:\n" +
                        leadUser.getFullName() + " (" + employeeCode + ")"
        );
    }
}
