package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
import lombok.extern.slf4j.Slf4j;
import org.example.faceattendancesystem.dto.*;
import org.example.faceattendancesystem.entity.RefreshTokens;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.UserMapper;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.repository.PositionRepository;
import org.example.faceattendancesystem.security.JwtTokenProvider;
import org.example.faceattendancesystem.service.UserService;
import org.example.faceattendancesystem.service.RefreshTokenService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

/**
 @RestController là sự kết hợp của hai annotation:
 @Controller: Đánh dấu class là một Controller.
 @ResponseBody: Đây là annotation quan trọng. Nó chỉ đạo Spring rằng giá trị trả về của phương thức này phải được chuyển đổi thành body của HTTP Response.

 */

@RestController//để spring biết đây là file của controller và sẽ được cung cấp CRUD và là nơi nhận HTTP request và trả response.
//Tự động chuyển object đó thành JSON để trả về HTTP response cho client.
@RequestMapping("/api/user/auth")//Định nghĩa route base URl
@Slf4j
public class UserController {
    @Autowired
    private UserService userService;// khởi tạo objects do UserService là inerface nên kkhi gọi autowire nó sẽ khởi tạo objects dùm bằng cách tạo 1 class ẩn xong implent Userservice kèm với method CRUD sẵn có cảu proxyy
    @Autowired
    private PositionRepository positionRepository;
    @Autowired
    private RefreshTokenService refreshTokenService;
    @Autowired
    private JwtTokenProvider tokenProvider; // <--- THÊM DÒNG NÀY
    @Autowired
    private DepartmentRepository departmentRepository;

    @PostMapping("/login")
//Đánh dâus đây là route endpoint ví dụ: POST/RequestMapping/PostMapping-> Post/api/users/login
    public  ResponseEntity<LoginResponeDTO> login(@Valid @RequestBody LoginRequestDTO request) {

        LoginResponeDTO response = userService.login(request);
        // Tạo refresh token
        RefreshTokens refreshToken = refreshTokenService.createRefreshToken(request.getLoginId());
        response.setRefreshToken(refreshToken.getToken());
        log.debug("Response: {}", response);
        return ResponseEntity.ok(response);
    }

    @PostMapping("/logout")
    public ResponseEntity<String> logout(@Valid @RequestBody LogoutRequestDTO request) {
            String tokenToRevoke= request.getRefreshToken();
             RefreshTokens verifiedToken = refreshTokenService.verifyRefreshToken(tokenToRevoke);
             Users user = verifiedToken.getUsers(); // Lấy User Entity từ Refresh Token
        if (user.getRole().name().equals("ADMIN")) {
            // Ném lỗi nếu User là EMPLOYEE/USER cố gắng Logout qua cổng ADMIN
            throw new BusinessException(ErrorCode.UNAUTHORIZED, "Chỉ Admin mới được Logout qua cổng này.");
        }
            refreshTokenService.revokeToken(tokenToRevoke);
        return ResponseEntity.ok("Đăng xuất thành công, Refresh Token đã bị thu hồi.");
    }

    @PostMapping("/refresh-token")
    public ResponseEntity <LoginResponeDTO> refreshToken(@Valid @RequestBody RefreshTokenRequestDTO request) {
        // 1. Xác thực Refresh Token cũ
        RefreshTokens verifiedToken = refreshTokenService.verifyRefreshToken(request.getRefreshToken());
        Users user = verifiedToken.getUsers();
        // 2. (Tùy chọn) Thu hồi Refresh Token cũ (Rotating Refresh Token)
        refreshTokenService.revokeToken(request.getRefreshToken());
        // 3. Tạo Access Token mới
        String newAccessToken = tokenProvider.generateToken(user);
        // 4. Tạo Refresh Token mới (Rotating Refresh Token)
        RefreshTokens newRefreshToken = refreshTokenService.createRefreshToken(user.getEmail());
        // 5. Chuẩn bị Response DTO và trả về
        LoginResponeDTO response = UserMapper.toLoginResponseDTO(user, newAccessToken);
        response.setRefreshToken(newRefreshToken.getToken());

        return ResponseEntity.ok(response);
    }

    @PostMapping("/change-password")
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

