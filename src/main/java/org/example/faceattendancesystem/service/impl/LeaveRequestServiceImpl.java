//package org.example.faceattendancesystem.service.impl;
//
//import lombok.RequiredArgsConstructor;
//import org.example.faceattendancesystem.dto.LeaveRequestAdminDTO;
//import org.example.faceattendancesystem.dto.LeaveRequestDTO;
//import org.example.faceattendancesystem.entity.LeaveRequest;
//import org.example.faceattendancesystem.entity.Users;
//import org.example.faceattendancesystem.enums.LeaveStatus;
//import org.example.faceattendancesystem.enums.LeaveType;
//import org.example.faceattendancesystem.exception.BusinessException;
//import org.example.faceattendancesystem.exception.ErrorCode;
//import org.example.faceattendancesystem.mapper.LeaveRequestAdminMapper;
//import org.example.faceattendancesystem.repository.LeaveRequestRepository;
//import org.example.faceattendancesystem.repository.UsersRepository;
//import org.example.faceattendancesystem.service.AttendanceService;
//import org.example.faceattendancesystem.service.LeaveRequestService;
//import org.springframework.stereotype.Service;
//import org.springframework.transaction.annotation.Transactional;
//
//import java.time.LocalDate;
//import java.time.LocalDateTime;
//import java.util.List;
//
//@Service
//@RequiredArgsConstructor
//public class LeaveRequestServiceImpl implements LeaveRequestService {
//
//    private final LeaveRequestRepository leaveRequestRepository;
//    private final UsersRepository usersRepository;
//    private final AttendanceService attendanceService;
//
//    @Override
//    @Transactional
//    public LeaveRequest createLeaveRequest(String identifier, LeaveRequestDTO dto) {
//        // Kiểm tra nhân viên tồn tại
//        Users employee = usersRepository.findByLoginId(identifier)  // ← DÙNG findByLoginId!
//                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Nhân viên không tồn tại"));
//
//        String employeeCode = employee.getEmployeeCode();
//
//        LocalDate leaveDate = LocalDate.parse(dto.getLeaveDate());
//
//        // Không cho xin ngày trong quá khứ
//        if (leaveDate.isBefore(LocalDate.now())) {
//            throw new BusinessException(ErrorCode.LEAVE_REQUEST_PAST_DATE, "Không thể xin nghỉ ngày trong quá khứ");
//        }
//
//        // Kiểm tra trùng đơn (PENDING hoặc APPROVED)
//        boolean exists = leaveRequestRepository.existsByEmployeeCodeAndLeaveDateAndStatus(
//                employeeCode, leaveDate, LeaveStatus.PENDING)
//                || leaveRequestRepository.existsByEmployeeCodeAndLeaveDateAndStatus(
//                employeeCode, leaveDate, LeaveStatus.APPROVED);
//
//        if (exists) {
//            throw new BusinessException(ErrorCode.LEAVE_REQUEST_CONFLICT, "Bạn đã có đơn xin nghỉ cho ngày này!");
//        }
//
//        LeaveRequest request = new LeaveRequest();
//        request.setEmployeeCode(employeeCode);
//        request.setLeaveDate(leaveDate);
//        request.setLeaveType(LeaveType.valueOf(dto.getLeaveType()));
//        request.setReason(dto.getReason());
//        request.setStatus(LeaveStatus.PENDING);
//        request.setCreatedAt(LocalDateTime.now());
//        request.setUpdatedAt(LocalDateTime.now());
//
//        return leaveRequestRepository.save(request);
//    }
//
//    @Override
//    public List<LeaveRequestAdminDTO> getPendingLeaves() {
//        List<LeaveRequest> pendingLeaves = leaveRequestRepository.findByStatusOrderByCreatedAtDesc(LeaveStatus.PENDING);
//
//        return pendingLeaves.stream().map(lr -> {
//            Users user = usersRepository.findByEmployeeCode(lr.getEmployeeCode())
//                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED, "Người dùng không tồn tại"));
//            return LeaveRequestAdminMapper.toAdminDTO(lr, user);
//        }).toList();
//    }
//
//    @Override
//    @Transactional
//    public LeaveRequest approveLeave(Long leaveId, String adminNote) {
//        LeaveRequest request = leaveRequestRepository.findById(leaveId)
//                .orElseThrow(() -> new BusinessException(ErrorCode.LEAVE_REQUEST_NOT_FOUND, "Không tìm thấy đơn"));
//
//        if (request.getStatus() != LeaveStatus.PENDING) {
//            throw new BusinessException(ErrorCode.LEAVE_REQUEST_ALREADY_PROCESSED, "Đơn đã được xử lý");
//        }
//
//        request.setStatus(LeaveStatus.APPROVED);
//        request.setAdminNote(adminNote);
//        request.setUpdatedAt(LocalDateTime.now());
//
//        LeaveRequest saved = leaveRequestRepository.save(request);
//
//        // TỰ ĐỘNG đánh dấu vắng có phép trong AttendanceLog
//        attendanceService.markAttendanceByLeaveType(
//                saved.getEmployeeCode(),
//                saved.getLeaveDate(),
//                saved.getLeaveType()
//        );
//
//        return saved;
//    }
//
//    @Override
//    @Transactional
//    public LeaveRequest rejectLeave(Long leaveId, String reason) {
//        LeaveRequest request = leaveRequestRepository.findById(leaveId)
//                .orElseThrow(() -> new BusinessException(ErrorCode.LEAVE_REQUEST_NOT_FOUND, "Không tìm thấy đơn"));
//
//        if (request.getStatus() != LeaveStatus.PENDING) {
//            throw new BusinessException(ErrorCode.LEAVE_REQUEST_ALREADY_PROCESSED, "Đơn đã được xử lý");
//        }
//
//        request.setStatus(LeaveStatus.REJECTED);
//        request.setAdminNote(reason); // dùng adminNote để lưu lý do từ chối
//        request.setUpdatedAt(LocalDateTime.now());
//
//        return leaveRequestRepository.save(request);
//    }
//
//    @Override
//    public List<LeaveRequest> getLeavesByEmployeeCode(String employeeCode) {
//        return leaveRequestRepository.findByEmployeeCodeOrderByCreatedAtDesc(employeeCode);
//    }
//
//    @Override
//    public List<LeaveRequest> getApprovedLeavesByDate(LocalDate date) {
//        return leaveRequestRepository.findByLeaveDateAndStatus(date, LeaveStatus.APPROVED);
//    }
//}