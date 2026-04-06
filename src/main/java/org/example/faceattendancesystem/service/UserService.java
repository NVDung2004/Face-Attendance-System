package org.example.faceattendancesystem.service;

import org.example.faceattendancesystem.dto.*;

import java.util.List;

public interface UserService {
    /** Tạo method abstract cho interface UserService */
    LoginResponeDTO login(LoginRequestDTO request);

    RegisterResponeDTO register(RegisterRequestDTO request);

    boolean resetPassword(String employeeCode, String newPassword);

    boolean changePassword(String employeeCode, String oldPassword, String newPassword);

    List<UserManagementDTO> getAllUsersForAdmin();

    UpdateUserResponseDTO updateUser(String userId, UpdateUserDTO request);

    UpdateUserResponseDTO disableUser(String userId);

    UpdateUserResponseDTO enableUser(String userId);

    UpdateUserResponseDTO deleteUser(String userId);
}
