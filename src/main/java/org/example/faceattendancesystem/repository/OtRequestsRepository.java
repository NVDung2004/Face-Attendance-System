package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.OtRequests;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.OtRequestStatus;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface OtRequestsRepository extends JpaRepository<OtRequests, Long> {

    // Nhân viên xem đơn của mình
    List<OtRequests> findAllByUserOrderByCreatedAtDesc(Users user);

    // Lead/Admin xem đơn chờ duyệt
    List<OtRequests> findAllByApproverAndStatusOrderByCreatedAtDesc(Users approver, OtRequestStatus status);

    List<OtRequests> findAllByApproverAndStatus(Users approver, OtRequestStatus status);

    List<OtRequests> findAllByStatusOrderByCreatedAtDesc(OtRequestStatus status);

    // SỬA TẠI ĐÂY → ĐÚNG CHUẨN SPRING DATA JPA
    List<OtRequests> findAllByOrderByCreatedAtDesc();

    // Lọc theo ngày làm OT
    List<OtRequests> findAllByRequestDateBetween(LocalDateTime start, LocalDateTime end);

    // Tổng giờ OT đã duyệt
    @Query("SELECT COALESCE(SUM(o.requestHours), 0.0) FROM OtRequests o WHERE o.user = :user AND o.status = 'APPROVED'")
    Float getTotalApprovedHoursByUser(@Param("user") Users user);

    Long countByApproverAndStatus(Users approver, OtRequestStatus status);

    List<OtRequests> findAllByRequestDateBetweenAndStatus(LocalDateTime start, LocalDateTime end, OtRequestStatus status);

    @Query("SELECT o FROM OtRequests o WHERE YEAR(o.requestDate) = :year AND MONTH(o.requestDate) = :month ORDER BY o.requestDate DESC")
    List<OtRequests> findByYearAndMonth(@Param("year") int year, @Param("month") int month);

    List<OtRequests> findAllByProcessedByOrderByProcessedAtDesc(Users processedBy);
    List<OtRequests> findByUserAndStatusAndRequestDateBetween(
            Users user, OtRequestStatus status, LocalDateTime start, LocalDateTime end);
}