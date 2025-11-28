package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.OtRequestResponseDTO;
import org.example.faceattendancesystem.entity.OtRequests;

public class OtRequestMapper {

    public static OtRequestResponseDTO toResponseDTO(OtRequests entity) {
        OtRequestResponseDTO dto = new OtRequestResponseDTO();

        dto.setOtRequestId(entity.getOt_request_id());
        dto.setRequestDate(entity.getRequestDate());
        dto.setRequestHours(entity.getRequestHours());
        dto.setReason(entity.getReason());
        dto.setStatus(entity.getStatus().name());
        dto.setAdminNote(entity.getAdminNote());

        dto.setProcessedAt(entity.getProcessedAt());

        // --- Requester ---
        if (entity.getUser() != null) {
            dto.setRequesterEmployeeCode(entity.getUser().getEmployeeCode());
            dto.setRequesterFullName(entity.getUser().getFullName());
        }

        // --- Processed by (Admin hoặc Lead) ---
        if (entity.getProcessedBy() != null) {
            dto.setProcessedByFullName(entity.getProcessedBy().getFullName());
        }

        return dto;
    }
}
