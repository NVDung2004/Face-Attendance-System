package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.dto.PositionResponseDTO;
import org.example.faceattendancesystem.entity.Positions; // Đã sửa: Import đúng Positions Entity
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.PositionMapper;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.repository.PositionRepository;
import org.example.faceattendancesystem.service.PositionService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;
import java.util.stream.Collectors;

@Service
public class PositionServiceImpl implements PositionService {

    @Autowired
    private PositionRepository positionRepository;
    @Autowired
    private DepartmentRepository departmentRepository;

    @Override
    //Method dùng để lâý toàn bộ danh sách các positions
    public List<PositionResponseDTO> getAllPositions() {
        List<Positions> positions = positionRepository.findAll();
        return positions.stream()//chuyển List thành Stream
                .map(PositionMapper::toResponseDTO)//gọi hàm toResponseDTO của PositionMapper cho từng Positions
                //  Mỗi Positions bây giờ thành PositionResponseDTO
                .collect(Collectors.toList());
    }           //gom các món hàng vừa biến đổi lại thành List
    //-> nó sẽ trả về là List<PositionResponseDTO>

    @Override
    // Tìm vị trí theo ID
    /** “Nếu trong position có một đối tượng,
     thì gọi PositionMapper.positionResponseDTO() với đối tượng đó,
     và gói kết quả vào Optional mới.
     Nếu không có thì trả về Optional rỗng.”*/
    public Optional<PositionResponseDTO> getPositionById(Long id) {
        Optional<Positions> position = positionRepository.findById(id);
        return position.map(PositionMapper::toResponseDTO);
    }

    @Override
    // Tìm vị trí theo Tên
    public Optional<PositionResponseDTO> getPositionByName(String name) {
        // 1. Lấy Optional<Entity> từ DB
        Optional<Positions> position = positionRepository.findByName(name);

        // 2. Map Entity sang DTO (chỉ xảy ra nếu Entity tồn tại)
        return position.map(PositionMapper::toResponseDTO);//Goi hàm bên trái của class bên phải
    }

    @Override
    //Tạo mới Vị trí
    public Positions createPosition(Positions position) {
        if (positionRepository.existsByName(position.getName())) {

            throw new BusinessException(ErrorCode.CATEGORY_ALREADY_EXISTS);
        }
        Positions createdPosition = positionRepository.save(position);
       return  createdPosition;
    }

    @Override
    //Cập nhật Vị trí
    public Positions updatePosition(Long id, Positions position) {
        Positions existing = positionRepository.findById(id)
                .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND));
        existing.setName(position.getName());
        existing.setDepartment(position.getDepartment());// Cập nhật FK Department
        return positionRepository.save(existing);
    }

    @Override
    //Xóa Vị trí
    public void deletePosition(Long id) {
        if (!positionRepository.existsById(id)) {
            throw new BusinessException(ErrorCode.CATEGORY_NOT_FOUND);
        }
        positionRepository.deleteById(id);
    }

    @Override
    public boolean existsById(Long id) {
        return positionRepository.existsById(id);
    }

    @Override
    public boolean existsByName(String name) {
        return positionRepository.existsByName(name);
    }
}