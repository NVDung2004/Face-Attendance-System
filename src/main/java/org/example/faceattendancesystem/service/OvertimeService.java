// File: org.example.faceattendancesystem.service/OvertimeService.java (SỬA ĐỔI HOÀN CHỈNH)

package org.example.faceattendancesystem.service;

import org.example.faceattendancesystem.dto.OtRegistrationDTO;
import org.example.faceattendancesystem.dto.OtRequestDTO;
import org.example.faceattendancesystem.entity.Users;

import java.time.LocalDate;
import java.time.LocalTime;
import java.util.List;

public interface OvertimeService {

    String createOtRequest(OtRegistrationDTO request, String principal);

    //  HÀM MỚI (Admin GET): Trả về OtRequestDTO
    List<OtRequestDTO> getPendingOtRequests(LocalDate date);

    //  HÀM DUYỆT (Admin PUT): Giữ nguyên tên để Client Python không bị phá vỡ
    String reviewOtRequest(Long requestId, String status, String reviewNote, String principal); // Thêm principal để kiểm tra Admin
    LocalTime getApprovedOtEndTime(Users user, LocalDate date);

    //  HÀM EMPLOYEE GET
    List<OtRequestDTO> getMyOtRequests(String principal);

    String cancelOtRequest(Long requestId, String principal);
    double getRequestedOtHours(Users user, LocalDate date);
    boolean hasPendingOtRequest(Users user, LocalDate date);
}