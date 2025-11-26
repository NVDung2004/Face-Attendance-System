package org.example.faceattendancesystem.service;
import org.example.faceattendancesystem.dto.LoginRequestDTO;
import org.example.faceattendancesystem.dto.LoginResponeDTO;
import org.example.faceattendancesystem.dto.RegisterRequestDTO;
import org.example.faceattendancesystem.dto.RegisterResponeDTO;

public interface UserService {
    /**  Tạo method abstract cho interface UserService */
    LoginResponeDTO login(LoginRequestDTO request);
    RegisterResponeDTO register(RegisterRequestDTO request);
    boolean resetPassword(String employeeCode, String newPassword);
    boolean changePassword(String employeeCode, String oldPassword, String newPassword);
}
