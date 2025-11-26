package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
import org.example.faceattendancesystem.dto.*;
import org.example.faceattendancesystem.entity.RefreshTokens;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.UserMapper;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.security.JwtTokenProvider;
import org.example.faceattendancesystem.service.UserService;
import org.example.faceattendancesystem.service.RefreshTokenService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/api/admin/auth")
public class AdminController {
    @Autowired
    private JwtTokenProvider tokenProvider;
    @Autowired
    private UserService userService;

    @Autowired
    private RefreshTokenService refreshTokenService;
    @Autowired
    private UsersRepository usersRepository;

    @PostMapping("/login")
    @PreAuthorize("hasRole('ADMIN')")
    public LoginResponeDTO login(@Valid @RequestBody LoginRequestDTO request) {
        LoginResponeDTO response = userService.login(request);
        // Tạo refresh token cho admin
        Users user = usersRepository.findByLoginId(request.getLoginId())
                .orElseThrow(() -> new UsernameNotFoundException("User not found with username: " + request.getLoginId()));
        if (!user.getRole().name().equals("ADMIN")) {
            throw new RuntimeException("You do not have permission to login as admin");
        }
        RefreshTokens refreshToken = refreshTokenService.createRefreshToken(request.getLoginId());
        response.setRefreshToken(refreshToken.getToken());

        return response;
    }
    @PostMapping("/register")
    @PreAuthorize("hasRole('ADMIN')")// bảo mật cấp method để check lại lần nữa có đúng role ADMIN để sử dụng không
    public RegisterResponeDTO register(@Valid @RequestBody RegisterRequestDTO request){//Spring kích hoạt bộ kiểm tra validation trước khi chạy hàm controller.
        //parase từ body request bên fe hoặc testpostman chuuyển đi từ json sang objects  RegisterRequestDTO để request biến tham chiếu đại diện sẽ map các attrbute từ fe đưa xuống như kiểu có input parameter
        return userService.register(request); //return của controller phải đại diện cho dữ liệu FE sẽ nhận lại,
    }
    @PostMapping("/logout")
    public ResponseEntity<String> logout(@Valid @RequestBody RefreshTokenRequestDTO request) {
        String tokenToRevoke = request.getRefreshToken();
        // 1. Xác thực Refresh Token và LẤY ENTITY USERS
        RefreshTokens verifiedToken = refreshTokenService.verifyRefreshToken(tokenToRevoke);
        Users user = verifiedToken.getUsers();
        // 2. KIỂM TRA ROLE
        if (!user.getRole().name().equals("ADMIN")) {
            // Ném lỗi nếu User là ADMIN cố gắng Logout qua cổng USER
            throw new BusinessException(ErrorCode.UNAUTHORIZED, "Admin không được phép Logout qua cổng nhân viên.");
        }
        // 3. Thu hồi token nếu Role hợp lệ
        refreshTokenService.revokeToken(tokenToRevoke);
        return ResponseEntity.ok("Đăng xuất thành công.");
    }
    @PostMapping("/refresh-token")
    public ResponseEntity<LoginResponeDTO> refreshToken(@Valid @RequestBody RefreshTokenRequestDTO request) {
        // 1. Xác thực Refresh Token cũ
        RefreshTokens verifiedToken = refreshTokenService.verifyRefreshToken(request.getRefreshToken());
        Users user = verifiedToken.getUsers();
        // 2. (Tùy chọn) Thu hồi Refresh Token cũ (Rotating Refresh Token)
        refreshTokenService.revokeToken(request.getRefreshToken());
        // 3. Tạo Access Token mới
        String newAccessToken = tokenProvider.generateToken(user);
        // 4. Tạo Refresh Token mới (Rotating Refresh Token)
        // Dùng email/loginId để tạo Refresh Token mới
        RefreshTokens newRefreshToken = refreshTokenService.createRefreshToken(user.getEmail());
        // 5. Chuẩn bị Response DTO và trả về
        LoginResponeDTO response = UserMapper.toLoginResponseDTO(user, newAccessToken);
        response.setRefreshToken(newRefreshToken.getToken());
        return ResponseEntity.ok(response);
    }
    @PostMapping("/reset-password")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, Object>> resetPassword(@RequestBody Map<String, String> request) {
        try {
            String employeeCode = request.get("employeeCode");
            String newPassword = request.get("newPassword");

            if (employeeCode == null || newPassword == null) {
                return ResponseEntity.badRequest()
                        .body(Map.of("error", "Employee code and new password are required"));
            }

            userService.resetPassword(employeeCode, newPassword);

            return ResponseEntity.ok(Map.of(
                    "message", "Password reset successfully",
                    "employeeCode", employeeCode
            ));

        } catch (BusinessException e) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }
    @PostMapping("/change-password")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, Object>> changePassword(
            @RequestBody Map<String, String> request,
            Authentication auth) {
        try {
            String employeeCode = request.get("employeeCode");
            String oldPassword = request.get("oldPassword");
            String newPassword = request.get("newPassword");

            // If employee, only allow changing own password
            if (auth.getAuthorities().stream()
                    .anyMatch(a -> a.getAuthority().equals("ROLE_EMPLOYEE"))) {
                // TODO: Get employee code from token
            }

            userService.changePassword(employeeCode, oldPassword, newPassword);

            return ResponseEntity.ok(Map.of(
                    "message", "Password changed successfully",
                    "employeeCode", employeeCode
            ));

        } catch (BusinessException e) {
            return ResponseEntity.badRequest()
                    .body(Map.of("error", e.getMessage()));
        }
    }
}