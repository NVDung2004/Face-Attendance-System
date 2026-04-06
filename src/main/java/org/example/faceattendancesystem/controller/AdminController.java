package org.example.faceattendancesystem.controller;

import jakarta.validation.Valid;
import org.example.faceattendancesystem.dto.*;
import org.example.faceattendancesystem.entity.*;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.UserMapper;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.repository.JobLevelRepository;
import org.example.faceattendancesystem.repository.PositionRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.security.JwtTokenProvider;
import org.example.faceattendancesystem.service.DepartmentService;
import org.example.faceattendancesystem.service.UserService;
import org.example.faceattendancesystem.service.RefreshTokenService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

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
    @Autowired
    private DepartmentRepository departmentRepository;
    @Autowired
    private PositionRepository positionRepository;
    @Autowired
    private JobLevelRepository  jobLevelRepository;
    @PostMapping("/login")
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

            if (employeeCode == null || employeeCode.isBlank()) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Employee code is required");
            }

            if (newPassword == null || newPassword.length() < 6) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Password must be at least 6 characters");
            }

            boolean success = userService.resetPassword(employeeCode, newPassword);

            if (success) {
                return ResponseEntity.ok(Map.of(
                        "success", true,
                        "message", "Password reset successfully",
                        "employeeCode", employeeCode
                ));
            } else {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Failed to reset password");
            }

        } catch (BusinessException e) {
            return ResponseEntity.badRequest()
                    .body(Map.of("success", false, "error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.badRequest()
                    .body(Map.of("success", false, "error", "System error: " + e.getMessage()));
        }
    }

    /**
     * ADMIN: Change own password (cần old password)
     * Endpoint: POST /api/admin/auth/change-password
     */
    @PostMapping("/change-password")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<Map<String, Object>> changePassword(
            @RequestBody Map<String, String> request,
            Authentication auth) {
        try {
            String employeeCode = request.get("employeeCode");
            String oldPassword = request.get("oldPassword");
            String newPassword = request.get("newPassword");

            // Validation
            if (employeeCode == null || oldPassword == null || newPassword == null) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "All fields are required");
            }

            if (newPassword.length() < 6) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Password must be at least 6 characters");
            }

            if (oldPassword.equals(newPassword)) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "New password must be different from current password");
            }

            // Change password
            boolean success = userService.changePassword(employeeCode, oldPassword, newPassword);

            if (success) {
                return ResponseEntity.ok(Map.of(
                        "success", true,
                        "message", "Password changed successfully",
                        "employeeCode", employeeCode
                ));
            } else {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Failed to change password");
            }

        } catch (BusinessException e) {
            return ResponseEntity.badRequest()
                    .body(Map.of("success", false, "error", e.getMessage()));
        } catch (Exception e) {
            return ResponseEntity.badRequest()
                    .body(Map.of("success", false, "error", "System error: " + e.getMessage()));
        }
    }
    @GetMapping("/users-status")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<List<UserManagementDTO>> getUsersStatus() {
        List<UserManagementDTO> list = userService.getAllUsersForAdmin();
        return ResponseEntity.ok(list);
    }

    /**
     * ADMIN: Update user information
     * Endpoint: PUT /api/admin/auth/users/{userId}
     */
    @PutMapping("/users/{userId}")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<UpdateUserResponseDTO> updateUser(
            @PathVariable String userId,
            @Valid @RequestBody UpdateUserDTO request) {
        try {
            UpdateUserResponseDTO response = userService.updateUser(userId, request);
            return ResponseEntity.ok(response);
        } catch (BusinessException e) {
            return ResponseEntity.badRequest()
                    .body(UpdateUserResponseDTO.builder()
                            .message("Error: " + e.getMessage())
                            .build());
        } catch (Exception e) {
            return ResponseEntity.badRequest()
                    .body(UpdateUserResponseDTO.builder()
                            .message("System error: " + e.getMessage())
                            .build());
        }
    }

    /**
     * ADMIN: Disable (deactivate) user
     * Endpoint: POST /api/admin/auth/users/{userId}/disable
     */
    @PostMapping("/users/{userId}/disable")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<UpdateUserResponseDTO> disableUser(
            @PathVariable String userId) {
        try {
            UpdateUserResponseDTO response = userService.disableUser(userId);
            return ResponseEntity.ok(response);
        } catch (BusinessException e) {
            return ResponseEntity.badRequest()
                    .body(UpdateUserResponseDTO.builder()
                            .message("Error: " + e.getMessage())
                            .build());
        } catch (Exception e) {
            return ResponseEntity.badRequest()
                    .body(UpdateUserResponseDTO.builder()
                            .message("System error: " + e.getMessage())
                            .build());
        }
    }

    /**
     * ADMIN: Get all employees in the company
     * Endpoint: GET /api/admin/auth/employees
     */
    @GetMapping("/employees")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<List<UserManagementDTO>> getAllEmployees() {
        try {
            List<UserManagementDTO> employees = userService.getAllUsersForAdmin();
            return ResponseEntity.ok(employees);
        } catch (Exception e) {
            return ResponseEntity.badRequest().build();
        }
    }

    /**
     * ADMIN: Get job levels by department and position
     * Endpoint: GET /api/admin/auth/job-levels?deptId={deptId}&posId={posId}
     */
    @GetMapping("/job-levels")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<List<JobLevelResponseDTO>> getJobLevelsByDepartmentAndPosition(
            @RequestParam Long deptId,
            @RequestParam Long posId) {
        try {
            Department department = departmentRepository.findById(deptId)
                    .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND, 
                            "Department not found"));
            
            Positions position = positionRepository.findById(posId)
                    .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND, 
                            "Position not found"));
            
            List<JobLevel> jobLevels = jobLevelRepository.findByDepartmentAndPosition(department, position);
            
            List<JobLevelResponseDTO> response = jobLevels.stream()
                    .map(jl -> JobLevelResponseDTO.builder()
                            .levelId(jl.getId())
                            .levelName(jl.getLevelName())
                            .baseSalary(jl.getBaseSalary())
                            .hourlyRate(jl.getHourlyRate())
                            .build())
                    .collect(Collectors.toList());
            
            return ResponseEntity.ok(response);
            
        } catch (BusinessException e) {
            return ResponseEntity.badRequest().build();
        } catch (Exception e) {
            return ResponseEntity.badRequest().build();
        }
    }

    /**
     * ADMIN: Enable user (reactivate disabled user)
     * Endpoint: POST /api/admin/auth/users/{userId}/enable
     */
    @PostMapping("/users/{userId}/enable")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<UpdateUserResponseDTO> enableUser(@PathVariable String userId) {
        try {
            UpdateUserResponseDTO response = userService.enableUser(userId);
            return ResponseEntity.ok(response);
        } catch (BusinessException e) {
            return ResponseEntity.badRequest().body(UpdateUserResponseDTO.builder()
                    .message(e.getMessage())
                    .build());
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(UpdateUserResponseDTO.builder()
                    .message("Failed to enable user: " + e.getMessage())
                    .build());
        }
    }

    /**
     * ADMIN: Delete user permanently
     * Endpoint: DELETE /api/admin/auth/users/{userId}
     */
    @DeleteMapping("/users/{userId}")
    @PreAuthorize("hasRole('ADMIN')")
    public ResponseEntity<UpdateUserResponseDTO> deleteUser(@PathVariable String userId) {
        try {
            UpdateUserResponseDTO response = userService.deleteUser(userId);
            return ResponseEntity.ok(response);
        } catch (BusinessException e) {
            return ResponseEntity.badRequest().body(UpdateUserResponseDTO.builder()
                    .message(e.getMessage())
                    .build());
        } catch (Exception e) {
            return ResponseEntity.badRequest().body(UpdateUserResponseDTO.builder()
                    .message("Failed to delete user: " + e.getMessage())
                    .build());
        }
    }
}
