package org.example.faceattendancesystem.dto;

import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;
import org.example.faceattendancesystem.enums.Status;

@Data
@Builder
@AllArgsConstructor
@NoArgsConstructor
public class UserManagementDTO {
    private String userId; // Entity của bạn dùng String UUID
    private String employeeCode;
    private String fullName;
    private String email;
    private String phoneNumber;
    private String departmentName;
    private String positionName;
    private Status status;

    //  TRẠNG THÁI SINH TRẮC HỌC
    private boolean isFaceRegistered; // Đã đăng ký chưa?
    private boolean hasMaskSupport;   // Có hỗ trợ nhận diện khẩu trang không?
}