package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.OtApprovalStatus;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

@Repository
public interface AttendanceLogRepository extends JpaRepository<AttendanceLog, Long> {
                // Thống kê theo ngày: lấy tất cả logs của một ngày
                List<AttendanceLog> findAllByWorkDate(LocalDate date);
        // Thống kê theo tháng: lấy tất cả logs trong khoảng ngày
        List<AttendanceLog> findAllByWorkDateBetween(LocalDate start, LocalDate end);

    // Tìm bản ghi chấm công của một User cho ngày hôm đó, mà chưa có check-out time
    Optional<AttendanceLog> findByUserAndWorkDateAndCheckOutTimeIsNull(Users user, LocalDate workDate);

    // Tìm tất cả các bản ghi chấm công của một User
    List<AttendanceLog> findAllByUser(Users user);

    // Tìm bản ghi mới nhất (thường dùng cho các báo cáo nhanh)
    Optional<AttendanceLog> findTopByUserOrderByWorkDateDesc(Users user);
    List<AttendanceLog> findByWorkDate(LocalDate workDate);
    List<AttendanceLog> findByUserAndWorkDate(Users user, LocalDate workDate);
    List<AttendanceLog> findAllByUserAndWorkDate(Users user, LocalDate workDate);
    void deleteByUserAndWorkDate(Users user, LocalDate workDate);
    long countByWorkDate(LocalDate workDate);
    List<AttendanceLog> findByUserAndCheckInTimeBetween(Users user, LocalDateTime start, LocalDateTime end);
    List<AttendanceLog> findByWorkDateAndOtMinutesGreaterThanAndOtApprovalStatus(
            LocalDate workDate,
            Integer otMinutes,
            OtApprovalStatus otApprovalStatus
    );

    /**
     * Đếm số logs OT pending trong tháng
     */
    @Query("SELECT COUNT(al) FROM AttendanceLog al WHERE MONTH(al.workDate) = :month " +
            "AND YEAR(al.workDate) = :year AND al.otApprovalStatus = 'PENDING' AND al.otMinutes > 0")
    long countPendingOtInMonth(@Param("month") int month, @Param("year") int year);

    @Query("SELECT al FROM AttendanceLog al JOIN FETCH al.user u WHERE al.workDate = :workDate")
    List<AttendanceLog> findByWorkDateWithUser(@Param("workDate") LocalDate workDate);

        /**
         * Lấy tất cả log trong khoảng ngày, kèm thông tin user (dùng cho chi tiết theo tháng)
         */
        @Query("SELECT al FROM AttendanceLog al JOIN FETCH al.user u WHERE al.workDate BETWEEN :start AND :end")
        List<AttendanceLog> findAllByWorkDateBetweenWithUser(@Param("start") LocalDate start, @Param("end") LocalDate end);

}