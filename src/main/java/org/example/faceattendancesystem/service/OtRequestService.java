package org.example.faceattendancesystem.service;

import org.example.faceattendancesystem.dto.OtRequestCreateDTO;
import org.example.faceattendancesystem.dto.OtRequestResponseDTO;
import org.example.faceattendancesystem.entity.OtRequests;
import java.util.List;
import java.util.Optional;

public interface OtRequestService {

    // 1. Chức năng Nhân viên (Tạo yêu cầu)
    OtRequestResponseDTO createRequest(String requesterEmployeeCode, OtRequestCreateDTO request);

    // 2. Chức năng Admin/Manager (Phê duyệt/Từ chối)
    OtRequestResponseDTO updateRequestStatus(Long requestId, String approverEmployeeCode, String newStatus);

    // 3. Chức năng Xem (Admin/User)
    List<OtRequestResponseDTO> getAllRequests(String filterStatus); // Admin xem tất cả
    List<OtRequestResponseDTO> getRequestsByRequester(String requesterEmployeeCode); // User xem yêu cầu của mình

    Optional<OtRequestResponseDTO> getRequestById(Long requestId);
}