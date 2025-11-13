package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.OtRequestResponseDTO;
import org.example.faceattendancesystem.entity.OtRequests;
// ĐÃ XÓA: import org.example.faceattendancesystem.enums.Status;

public class OtRequestMapper {

    public static OtRequestResponseDTO toResponseDTO(OtRequests entity) {
        OtRequestResponseDTO dto = new OtRequestResponseDTO();

        dto.setOtRequestId(entity.getOt_request_id());
        dto.setRequestDate(entity.getRequest_date());
        dto.setRequestHours(entity.getRequest_hours());
        // Chuyển Enum sang String
        dto.setStatus(entity.getStatus().name());

        // Thông tin người yêu cầu
        dto.setRequesterEmployeeCode(entity.getUser().getEmployeeCode());
        dto.setRequesterFullName(entity.getUser().getFullName());
        dto.setReason(entity.getReason());
        // Thông tin người phê duyệt (Kiểm tra null trước)
        if (entity.getApprover() != null) {
            dto.setApproverFullName(entity.getApprover().getFullName());
            // Giữ nguyên logic cũ: Dùng created_at như một giá trị tạm thời cho approvedAt
            dto.setApprovedAt(entity.getCreated_at());
        }

        return dto;
    }
}