package org.example.faceattendancesystem.service;

// Phải import Entity Positions
import org.example.faceattendancesystem.dto.PositionResponseDTO;
import org.example.faceattendancesystem.entity.Positions;
import org.example.faceattendancesystem.enums.Position; // Enum không cần thiết cho CRUD Entity

import java.util.List;
import java.util.Optional;

public interface PositionService {
    // 1. Lấy ra danh sách toàn bộ các vị trí công việc
    List<PositionResponseDTO> getAllPositions();

    // 2. Tìm kiếm và lấy thông tin của position
    Optional<PositionResponseDTO> getPositionById(Long id);

    // 3. Tìm kiếm và lấy thông tin vị trí dựa trên tên
    Optional<PositionResponseDTO> getPositionByName(String name);

    // 4. Thêm một positions mới
    Positions createPosition(Positions position);

    // 5. Cập nhật thông tin của position
    Positions updatePosition(Long id, Positions position);
    //6. Xoá position dựa trên id
    void deletePosition(Long id);
    //7. Check xem có postion đó không dựa trên id
    boolean existsById(Long id);
    //8. Check xem có postion đó không dựa trên name
    boolean existsByName(String name);
}