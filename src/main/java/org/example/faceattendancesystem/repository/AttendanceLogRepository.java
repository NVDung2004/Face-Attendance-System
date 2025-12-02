package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.AttendanceLog;
import org.example.faceattendancesystem.entity.Users;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

@Repository
public interface AttendanceLogRepository extends JpaRepository<AttendanceLog, Long> {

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

}