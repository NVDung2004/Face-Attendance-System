// File: OtRequestRepository.java (Interface)
package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.OtRequest;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.OtApprovalStatus;
import org.springframework.data.jpa.repository.JpaRepository;

import java.time.LocalDate;
import java.util.List;
import java.util.Optional;

public interface OtRequestRepository extends JpaRepository<OtRequest, Long> {

    //  Tìm đơn OT của User trong một ngày cụ thể (Dùng để kiểm tra trùng lặp)
    Optional<OtRequest> findByUserAndRequestDate(Users user, LocalDate requestDate);

    // Lấy tất cả đơn OT của User (Dùng cho Employee History Dialog)
    List<OtRequest> findAllByUserOrderByRequestDateDesc(Users user);

    // Phương thức mới: Lấy danh sách các đơn đang chờ duyệt (PENDING) trong một ngày
    List<OtRequest> findByRequestDateAndStatus(LocalDate requestDate, OtApprovalStatus status);

    //  HÀM MỚI: Tìm TẤT CẢ requests cho một ngày (dùng trong Admin)
    List<OtRequest> findByRequestDate(LocalDate requestDate);

    //  HÀM MỚI HƠN: Tìm TẤT CẢ requests (Không lọc theo ngày)
    List<OtRequest> findAllByOrderByRequestDateDescCreatedAtDesc();

    boolean existsByUserAndRequestDateAndStatus(Users user, LocalDate requestDate, OtApprovalStatus status);

    // Lấy tất cả đơn OT của user cho một ngày (cho phép nhiều đơn/ngày)
    List<OtRequest> findAllByUserAndRequestDate(Users user, LocalDate requestDate);
}