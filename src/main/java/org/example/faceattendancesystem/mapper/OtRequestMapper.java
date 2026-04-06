// package org.example.faceattendancesystem.mapper;

// import org.example.faceattendancesystem.dto.OtRequestResponseDTO;
// import org.example.faceattendancesystem.entity.OtRequests;

// public class OtRequestMapper {

// public static OtRequestResponseDTO toResponseDTO(OtRequests entity) {
// OtRequestResponseDTO dto = new OtRequestResponseDTO();

// dto.setOtRequestId(entity.getOt_request_id());
// dto.setRequestDate(entity.getRequestDate());
// dto.setRequestHours(entity.getRequestHours());
// dto.setReason(entity.getReason());
// dto.setStatus(entity.getStatus().name());
// dto.setAdminNote(entity.getAdminNote());

// dto.setProcessedAt(entity.getProcessedAt());

// // --- Requester ---
// if (entity.getUser() != null) {
// dto.setRequesterEmployeeCode(entity.getUser().getEmployeeCode());
// dto.setRequesterFullName(entity.getUser().getFullName());
// }

// // --- Processed by (Admin hoặc Lead) ---
// if (entity.getProcessedBy() != null) {
// dto.setProcessedByFullName(entity.getProcessedBy().getFullName());
// }

// return dto;
// }
// }
package org.example.faceattendancesystem.mapper;

import org.example.faceattendancesystem.dto.OtRequestDTO;
import org.example.faceattendancesystem.entity.OtRequest;

import java.time.LocalDateTime;
import java.util.Optional;

public class OtRequestMapper {

    public static OtRequestDTO toDTO(OtRequest otRequest) {
        OtRequestDTO dto = new OtRequestDTO();

        dto.setId(otRequest.getId());
        dto.setRequestDate(otRequest.getRequestDate().toString());
        dto.setHoursRequested(otRequest.getHoursRequested());
        dto.setReason(otRequest.getReason());
        dto.setStatus(otRequest.getStatus().name());
        dto.setCreatedAt(otRequest.getCreatedAt().toString());

        // Lấy thông tin nhân viên
        dto.setEmployeeCode(otRequest.getUser().getEmployeeCode());
        dto.setFullName(otRequest.getUser().getFullName());

        // Lấy thông tin người duyệt (nếu có)
        dto.setApproverName(Optional.ofNullable(otRequest.getApprover())
                .map(u -> u.getFullName())
                .orElse(null));

        dto.setReviewNote(otRequest.getReviewNote());
        dto.setReviewedAt(Optional.ofNullable(otRequest.getReviewedAt())
                .map(LocalDateTime::toString)
                .orElse(null));

        return dto;
    }
}