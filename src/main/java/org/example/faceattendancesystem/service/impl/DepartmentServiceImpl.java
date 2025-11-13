package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.service.DepartmentService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;

@Service
public class DepartmentServiceImpl implements DepartmentService {

    @Autowired
    private DepartmentRepository departmentRepository;

    @Override
    // Lấy danh sách tất cả các phòng ban
    public List<Department> getAllDepartments() {
        return departmentRepository.findAll();
    }

    @Override
    // Lấy phòng ban theo ID, trả về Optional để xử lý trường hợp không tồn tại
    public Optional<Department> getDepartmentById(Long id) {
        return departmentRepository.findById(id);
    }

    @Override
    // Lấy phòng ban theo tên, trả về Optional để xử lý trường hợp không tồn tại

    public Optional<Department> getDepartmentByName(String name) {
        return departmentRepository.findByName(name);
    }

    @Override
    // Tạo mới một phòng ban
    // Nếu đã tồn tại tên phòng ban đó, ném ra BusinessException
    public Department createDepartment(Department department) {
        if (departmentRepository.existsByName(department.getName())) {
            throw new BusinessException(ErrorCode.CATEGORY_ALREADY_EXISTS);
        }
        return departmentRepository.save(department);
    }

    @Override
    // Cập nhật tên phòng ban theo ID
    // Nếu không tồn tại ID, ném ra BusinessException
    public Department updateDepartment(Long id, Department department) {
        Department existing = departmentRepository.findById(id)
                .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND));
        existing.setName(department.getName());
        return departmentRepository.save(existing);
    }

    @Override
    // Xóa phòng ban theo ID
    // Nếu không tồn tại ID, ném ra BusinessException
    public void deleteDepartment(Long id) {
        if (!departmentRepository.existsById(id)) {
            throw new BusinessException(ErrorCode.CATEGORY_NOT_FOUND);
        }
        departmentRepository.deleteById(id);
    }

    @Override
    // Kiểm tra phòng ban có tồn tại theo ID hay không
    public boolean existsById(Long id) {
        return departmentRepository.existsById(id);
    }

    @Override
    public boolean existsByName(String name) {
        return departmentRepository.existsByName(name);
    }
}
