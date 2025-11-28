package org.example.faceattendancesystem.service;

import org.example.faceattendancesystem.dto.OtRequestCreateDTO;
import org.example.faceattendancesystem.dto.OtRequestResponseDTO;

import java.util.List;
import java.util.Optional;

public interface OtRequestService {

    // 1. Nhân viên tạo yêu cầu OT
    OtRequestResponseDTO createRequest(String requesterLoginId, OtRequestCreateDTO request);

    // 2. Nhân viên xem danh sách yêu cầu OT của mình
    List<OtRequestResponseDTO> getRequestsByRequester(String requesterLoginId);

    // 3. Admin duyệt / từ chối yêu cầu OT
    OtRequestResponseDTO updateRequestStatus(Long requestId, String approverLoginId, String newStatus, String adminNote);


    // 4. Admin xem tất cả yêu cầu OT (có thể lọc theo trạng thái)
    List<OtRequestResponseDTO> getAllRequests(String status);
    // 5. (Tùy chọn) Lấy chi tiết 1 yêu cầu theo ID
    Optional<OtRequestResponseDTO> getRequestById(Long requestId);
    // XÓA THẬT KHỎI DB - Chỉ Admin
    void hardDeleteOtRequest(Long requestId, String adminLoginId);

    // ẨN YÊU CẦU (Soft Delete) - Admin + Lead team được dùng
    void softDeleteOtRequest(Long requestId, String currentUserLoginId);

}