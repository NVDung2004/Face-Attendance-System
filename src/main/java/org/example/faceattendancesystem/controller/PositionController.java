package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
import org.example.faceattendancesystem.dto.PositionRequestDTO;
import org.example.faceattendancesystem.dto.PositionResponseDTO;
import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.Positions;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.PositionMapper;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.service.PositionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/admin/positions") // Chỉ Admin mới có quyền quản lý Positions
@PreAuthorize("hasRole('ADMIN')")
public class PositionController {

    @Autowired
    private PositionService positionService;

    @Autowired
    private DepartmentRepository departmentRepository; // Cần thiết để lấy Department Entity

    // Helper method để chuyển đổi Request DTO sang Entity (vì Service cần Entity để lưu DB)
    private Positions mapRequestToEntity(PositionRequestDTO dto) {
        // 1. Tìm Department Entity bằng ID
        Department department = departmentRepository.findById(dto.getDepartmentId())
                .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND)); // Sử dụng CATEGORY_NOT_FOUND cho Department

        // 2. Tạo Positions Entity
        Positions position = new Positions();
        position.setName(dto.getName());
        position.setDepartment(department); // Gán Foreign Key
        return position;
    }


    // --- 1. READ ALL ---
    @GetMapping
    public ResponseEntity<List<PositionResponseDTO>> getAllPositions() {
        // Service đã trả về List<PositionResponseDTO>
        List<PositionResponseDTO> positions = positionService.getAllPositions();
        if (positions.isEmpty()) {
            throw new BusinessException(ErrorCode.LIST_EMPTY);
        }
        return ResponseEntity.ok(positions);
    }


    // --- 2. READ BY ID ---
    @GetMapping("/{id}")
    public ResponseEntity<PositionResponseDTO> getPositionById(@PathVariable Long id) {
        // Service trả về Optional<PositionResponseDTO>
        PositionResponseDTO position = positionService.getPositionById(id)
                .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND));
        return ResponseEntity.ok(position);
    }


    // 3. CREATE
    @PostMapping
    public ResponseEntity<PositionResponseDTO> createPosition(@Valid @RequestBody PositionRequestDTO request) {
        // 1. Chuyển DTO Request sang Entity
        Positions positionEntity = mapRequestToEntity(request);

        // 2. Gọi Service để lưu vào DB
        Positions savedEntity = positionService.createPosition(positionEntity);

        // 3. Chuyển Entity đã lưu thành Response DTO để trả về
        PositionResponseDTO response = PositionMapper.toResponseDTO(savedEntity);

        return ResponseEntity.ok(response);
    }


    // 4. UPDATE
    @PutMapping("/{id}")
    public ResponseEntity<PositionResponseDTO> updatePosition(@PathVariable Long id,
                                                              @Valid @RequestBody PositionRequestDTO request) {
        // 1. Chuyển DTO Request sang Entity (để lấy Department FK mới)
        Positions updatedPositionData = mapRequestToEntity(request);

        // 2. Gọi Service để cập nhật (Service sẽ lo tìm Entity cũ và gán dữ liệu mới)
        Positions updatedEntity = positionService.updatePosition(id, updatedPositionData);

        // 3. Chuyển Entity đã cập nhật thành Response DTO để trả về
        PositionResponseDTO response = PositionMapper.toResponseDTO(updatedEntity);

        return ResponseEntity.ok(response);
    }


    //  5. DELETE
    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deletePosition(@PathVariable Long id) {
        positionService.deletePosition(id);
        return ResponseEntity.noContent().build();
    }
}