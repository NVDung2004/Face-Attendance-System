//package org.example.faceattendancesystem.mapper;
//
//import org.example.faceattendancesystem.dto.LeaveRequestAdminDTO;
//import org.example.faceattendancesystem.entity.LeaveRequest;
//import org.example.faceattendancesystem.entity.Users;
//
//public class LeaveRequestAdminMapper {
//
//    public static LeaveRequestAdminDTO toAdminDTO(LeaveRequest leaveRequest, Users user) {
//        LeaveRequestAdminDTO dto = new LeaveRequestAdminDTO();
//        dto.setId(leaveRequest.getId());
//        dto.setEmployeeCode(leaveRequest.getEmployeeCode());
//
//        // Sửa lỗi NullPointerException và ưu tiên an toàn
//        if (user != null) {
//            dto.setFullName(user.getFullName() != null ? user.getFullName() : "Unknown Employee");
//
//            // Kiểm tra từng cấp: Position → Department → Name
//            String deptName = "Unknown Department";
//            if (user.getPosition() != null &&
//                    user.getPosition().getDepartment() != null &&
//                    user.getPosition().getDepartment().getName() != null) {
//                deptName = user.getPosition().getDepartment().getName();
//            }
//            dto.setDepartment(deptName);
//        } else {
//            dto.setFullName("Deleted User");
//            dto.setDepartment("N/A");
//        }
//
//        dto.setLeaveType(leaveRequest.getLeaveType().name());
//        dto.setLeaveDate(leaveRequest.getLeaveDate());
//        dto.setStatus(leaveRequest.getStatus().name());
//        dto.setReason(leaveRequest.getReason());
//        dto.setAdminNote(leaveRequest.getAdminNote());
//        dto.setCreatedAt(leaveRequest.getCreatedAt());
//        return dto;
//    }
//}
