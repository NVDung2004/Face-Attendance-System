//package org.example.faceattendancesystem.repository;
//
//import org.example.faceattendancesystem.entity.LeaveRequest;
//import org.example.faceattendancesystem.enums.LeaveStatus;
//import org.example.faceattendancesystem.enums.LeaveType;
//import org.springframework.data.jpa.repository.JpaRepository;
//import org.springframework.data.jpa.repository.Query;
//import org.springframework.data.repository.query.Param;
//import org.springframework.stereotype.Repository;
//
//import java.time.LocalDate;
//import java.util.List;
//import java.util.Optional;
//
//@Repository
//public interface LeaveRequestRepository extends JpaRepository<LeaveRequest, Long> {
//
//    // ✅ Find by employee code
//    List<LeaveRequest> findByEmployeeCodeOrderByCreatedAtDesc(String employeeCode);
//
//    // ✅ Find by status
//    List<LeaveRequest> findByStatusOrderByCreatedAtDesc(LeaveStatus status);
//
//    // ✅ Find pending requests (for admin)
//    List<LeaveRequest> findByStatusOrderByLeaveDate(LeaveStatus status);
//
//    // ✅ Find by specific date and status
//    List<LeaveRequest> findByLeaveDateAndStatus(LocalDate leaveDate, LeaveStatus status);
//
//    // ✅ Find approved leaves by date (for attendance calculation)
//    List<LeaveRequest> findByLeaveDateAndStatusOrderByCreatedAt(LocalDate leaveDate, LeaveStatus status);
//
//    // ✅ Find by date range
//    @Query("SELECT l FROM LeaveRequest l WHERE l.leaveDate BETWEEN :startDate AND :endDate ORDER BY l.leaveDate")
//    List<LeaveRequest> findByDateRange(@Param("startDate") LocalDate startDate,
//                                       @Param("endDate") LocalDate endDate);
//
//    // ✅ Find by employee and date range
//    @Query("SELECT l FROM LeaveRequest l WHERE l.employeeCode = :employeeCode " +
//            "AND l.leaveDate BETWEEN :startDate AND :endDate ORDER BY l.leaveDate")
//    List<LeaveRequest> findByEmployeeAndDateRange(@Param("employeeCode") String employeeCode,
//                                                  @Param("startDate") LocalDate startDate,
//                                                  @Param("endDate") LocalDate endDate);
//
//    // ✅ Find by leave type
//    List<LeaveRequest> findByLeaveTypeAndStatusOrderByLeaveDate(LeaveType leaveType, LeaveStatus status);
//
//    // ✅ Count methods
//    long countByStatus(LeaveStatus status);
//    long countByEmployeeCodeAndStatus(String employeeCode, LeaveStatus status);
//    long countByLeaveTypeAndStatus(LeaveType leaveType, LeaveStatus status);
//
//    // ✅ Check if employee has leave on specific date
//    boolean existsByEmployeeCodeAndLeaveDateAndStatus(String employeeCode,
//                                                      LocalDate leaveDate,
//                                                      LeaveStatus status);
//
//    // ✅ Check if employee has pending leave for date
//    boolean existsByEmployeeCodeAndLeaveDateAndStatus(String employeeCode,
//                                                      LocalDate leaveDate,
//                                                      LeaveStatus... statuses);
//
//    // ✅ Find overlapping leave requests
//    @Query("SELECT l FROM LeaveRequest l WHERE l.employeeCode = :employeeCode " +
//            "AND l.leaveDate = :leaveDate AND l.status IN (:statuses)")
//    List<LeaveRequest> findOverlappingLeaves(@Param("employeeCode") String employeeCode,
//                                             @Param("leaveDate") LocalDate leaveDate,
//                                             @Param("statuses") List<LeaveStatus> statuses);
//
//    // ✅ Find recent requests by employee
//    @Query("SELECT l FROM LeaveRequest l WHERE l.employeeCode = :employeeCode " +
//            "ORDER BY l.createdAt DESC LIMIT :limit")
//    List<LeaveRequest> findRecentByEmployee(@Param("employeeCode") String employeeCode,
//                                            @Param("limit") int limit);
//
//    // ✅ Get statistics
//    @Query("SELECT l.status, COUNT(l) FROM LeaveRequest l GROUP BY l.status")
//    List<Object[]> getStatusStatistics();
//
//    @Query("SELECT l.leaveType, COUNT(l) FROM LeaveRequest l WHERE l.status = :status GROUP BY l.leaveType")
//    List<Object[]> getLeaveTypeStatistics(@Param("status") LeaveStatus status);
//
//    // ✅ Find expiring pending requests (older than X days)
//    @Query("SELECT l FROM LeaveRequest l WHERE l.status = 'PENDING' " +
//            "AND l.createdAt < :cutoffDate ORDER BY l.createdAt")
//    List<LeaveRequest> findExpiringPendingRequests(@Param("cutoffDate") java.time.LocalDateTime cutoffDate);
//}