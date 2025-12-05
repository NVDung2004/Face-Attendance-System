//package org.example.faceattendancesystem.service;
//
//import org.example.faceattendancesystem.dto.LeaveRequestAdminDTO;
//import org.example.faceattendancesystem.dto.LeaveRequestDTO;
//import org.example.faceattendancesystem.entity.LeaveRequest;
//
//import java.time.LocalDate;
//import java.util.List;
//
//public interface LeaveRequestService {
//
//    // Nhân viên tạo đơn
//    LeaveRequest createLeaveRequest(String employeeCode, LeaveRequestDTO dto);
//
//    // Admin: lấy danh sách chờ duyệt
//    List<LeaveRequestAdminDTO> getPendingLeaves();
//
//    // Admin: duyệt đơn
//    LeaveRequest approveLeave(Long leaveId, String adminNote);
//
//    // Admin: từ chối đơn
//    LeaveRequest rejectLeave(Long leaveId, String reason);
//
//    // Lấy tất cả đơn của nhân viên
//    List<LeaveRequest> getLeavesByEmployeeCode(String employeeCode);
//
//    // Lấy danh sách được duyệt theo ngày (dùng để đánh dấu vắng có phép)
//    List<LeaveRequest> getApprovedLeavesByDate(LocalDate date);
//}