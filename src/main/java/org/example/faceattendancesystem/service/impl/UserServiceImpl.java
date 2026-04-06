package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.dto.*;
import lombok.extern.slf4j.Slf4j;
import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.JobLevel;
import org.example.faceattendancesystem.entity.Positions;
import org.example.faceattendancesystem.enums.Role;
import org.example.faceattendancesystem.enums.Status;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.RegisterMapper;
import org.example.faceattendancesystem.mapper.UserManagementMapper;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.repository.JobLevelRepository;
import org.example.faceattendancesystem.repository.PositionRepository;
import org.example.faceattendancesystem.repository.RefreshTokensRepository;
import org.example.faceattendancesystem.security.JwtAuthenticationFilter;
import org.example.faceattendancesystem.security.JwtTokenProvider;
import org.example.faceattendancesystem.service.UserService;
import org.hibernate.query.sql.internal.ParameterRecognizerImpl;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.mapper.UserMapper;
import org.springframework.transaction.annotation.Transactional;
import java.math.BigDecimal;
import java.time.LocalDateTime;
import java.util.List;
import java.util.regex.Pattern;
import java.util.stream.Collectors;

@Slf4j
@Service // Tự động scan, tạo bean nên khi khai báo mình sẽ tạo ra 1 objects lưu vào
         // container khi muốn sử dụng objects của repo thì @autowired theo đúng kiểu dữ
         // liệu đó là sẽ moi objects đó ra được
public class UserServiceImpl implements UserService {

    //  STRONG PASSWORD VALIDATION PATTERN
    // Yêu cầu: Ít nhất 8 ký tự, có chữ hoa, chữ thường, số và ký tự đặc biệt
    private static final Pattern PASSWORD_PATTERN = Pattern.compile(
        "^(?=.*[0-9])(?=.*[a-z])(?=.*[A-Z])(?=.*[@#$%^&+=!]).{8,}$"
    );
    
    private static final String PASSWORD_REQUIREMENTS = 
        "Mật khẩu phải có ít nhất 8 ký tự, bao gồm: chữ HOA, chữ thường, số và ký tự đặc biệt (@#$%^&+=!)";

    @Autowired
    private UsersRepository usersRepository;// lấy object đã đăng ký đó ra dùng.
    @Autowired
    private PositionRepository positionRepository;
    @Autowired
    private DepartmentRepository departmentRepository;
    @Autowired
    private PasswordEncoder passwordEncoder;
    @Autowired
    private JwtTokenProvider jwtTokenProvider;
    @Autowired
    private AuthenticationManager authenticationManager;
    @Autowired
    private JobLevelRepository jobLevelRepository;
    @Autowired
    private RefreshTokensRepository refreshTokensRepository;

    @Override // khi implenments từ file service phải overide method do method đang là
              // abstract
    public LoginResponeDTO login(LoginRequestDTO request) {
        // tạo object Spring dùng tạm để giữ thông tin đăng nhập.
        var authToken = new UsernamePasswordAuthenticationToken(
                request.getLoginId(), // username (email / sdt / mã nhân viên)
                request.getPassword() // password
        );
        // Gọi AuthenticationManager để xác thực
        Authentication authentication = authenticationManager.authenticate(authToken);
        CustomUserDetailsImpl details = (CustomUserDetailsImpl) authentication.getPrincipal();// ép chuôi bên vế phải
                                                                                              // thành dạng objects
                                                                                              // CustomUserDetailsImpl
        // ->CustomUserDetailsImpl details=CustomUserDetailsImpl Usersdetail;
        Users user = details.getUser();
        String token = jwtTokenProvider.generateToken(user);
        LoginResponeDTO response = UserMapper.toLoginResponseDTO(user, token);// gắn những giá trị từ entity(table) qua
                                                                              // cho responseDTO của mapper nhằm khai
                                                                              // báo những filed cần thiết trả vêf
                                                                              // repsonse
        return response;
    }

    @Override
    public RegisterResponeDTO register(RegisterRequestDTO request) {

        // ===== 1. CHECK EMAIL / PHONE =====
        if (usersRepository.findByEmail(request.getEmail()).isPresent()) {
            throw new RuntimeException("Email đã tồn tại trong công ty");
        }
        if (usersRepository.existsByPhoneNumber(request.getPhoneNumber())) {
            throw new RuntimeException("Số điện thoại đã tồn tại trong công ty");
        }

        // ===== 2. LOAD POSITION & DEPARTMENT =====
        Positions position = positionRepository.findByName(request.getPositionName())
                .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND, "Position không tồn tại"));

        Department department = departmentRepository.findByName(request.getDepartmentName())
                .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND, "Department không tồn tại"));

        //  VALIDATE PASSWORD STRENGTH
        if (!PASSWORD_PATTERN.matcher(request.getPassword()).matches()) {
            throw new BusinessException(ErrorCode.WEAK_PASSWORD, PASSWORD_REQUIREMENTS);
        }

        // ===== 3. LOAD JOB LEVEL (nếu có nhập levelName) =====
        JobLevel jobLevel = null;
        if (request.getLevelName() != null && !request.getLevelName().trim().isEmpty()) {
            jobLevel = jobLevelRepository
                    .findByDepartmentAndPositionAndLevelNameIgnoreCase(
                            department,
                            position,
                            request.getLevelName().trim())
                    .orElseThrow(() -> new BusinessException(
                            ErrorCode.CATEGORY_NOT_FOUND,
                            "Không tìm thấy cấp bậc: " + request.getLevelName()));
        }

        // ===== 4. TẠO USER =====
        Users user = new Users();
        user.setPassword(passwordEncoder.encode(request.getPassword()));
        user.setFullName(request.getFullName());
        user.setEmail(request.getEmail());
        user.setPhoneNumber(request.getPhoneNumber());

        // GEN EMP CODE
        user.setEmployeeCode("EMP" + System.currentTimeMillis());

        user.setPosition(position);
        user.setRole(Role.EMPLOYEE);
        user.setStatus(Status.ACTIVATED);

        // ===== 5. GÁN JOB LEVEL + LƯƠNG KHUNG =====
        if (jobLevel != null) {
            user.setJobLevel(jobLevel);
            //  XÓA TOÀN BỘ LOGIC LƯƠNG Ở ĐÂY
        }

        // ===== 6. LƯƠNG THỎA THUẬN (nếu có) =====
        // if (request.getNegotiatedSalary() != null &&
        // !request.getNegotiatedSalary().trim().isEmpty()) {
        // try {
        // BigDecimal salary = new BigDecimal(
        // request.getNegotiatedSalary().replaceAll("[^0-9]", "")
        // );
        // user.setNegotiatedSalary(salary);
        // } catch (Exception e) {
        // throw new RuntimeException("Lương không hợp lệ");
        // }
        // }

        // ===== 7. SAVE USER =====
        Users savedUser = usersRepository.save(user);

        // ===== 8. RETURN DTO =====
        return RegisterMapper.toRegisterResponseDTO(savedUser);
    }

    @Override
    public boolean resetPassword(String employeeCode, String newPassword) {
        try {
            log.info("Resetting password for employee: {}", employeeCode);

            // Find user by employee code
            Users user = usersRepository.findByEmployeeCode(employeeCode)
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "Employee not found: " + employeeCode));

            //  STRONG PASSWORD VALIDATION
            if (!PASSWORD_PATTERN.matcher(newPassword).matches()) {
                throw new BusinessException(ErrorCode.WEAK_PASSWORD, PASSWORD_REQUIREMENTS);
            }

            // Hash new password
            String hashedPassword = passwordEncoder.encode(newPassword);
            user.setPassword(hashedPassword);
            user.setUpdatedAt(LocalDateTime.now());

            usersRepository.save(user);

            log.info(" Password reset successful for employee: {}", employeeCode);
            return true;

        } catch (BusinessException e) {
            log.error("Business error during password reset: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            log.error("Error resetting password for {}: {}", employeeCode, e.getMessage());
            throw new BusinessException(ErrorCode.WRONG_PASSWORD, "Failed to reset password");
        }
    }

    @Override
    public boolean changePassword(String employeeCode, String oldPassword, String newPassword) {
        try {
            log.info("Changing password for employee: {}", employeeCode);

            // Find user
            Users user = usersRepository.findByEmployeeCode(employeeCode)
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "Employee not found: " + employeeCode));

            // Verify old password
            if (!passwordEncoder.matches(oldPassword, user.getPassword())) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, "Current password is incorrect");
            }

            //  STRONG PASSWORD VALIDATION
            if (!PASSWORD_PATTERN.matcher(newPassword).matches()) {
                throw new BusinessException(ErrorCode.WEAK_PASSWORD, PASSWORD_REQUIREMENTS);
            }

            if (oldPassword.equals(newPassword)) {
                throw new BusinessException(ErrorCode.INVALID_INPUT,
                        "New password must be different from current password");
            }

            // Hash and save new password
            String hashedPassword = passwordEncoder.encode(newPassword);
            user.setPassword(hashedPassword);
            user.setUpdatedAt(LocalDateTime.now());

            usersRepository.save(user);

            log.info(" Password changed successfully for employee: {}", employeeCode);
            return true;

        } catch (BusinessException e) {
            log.error("Business error during password change: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            log.error("Error changing password for {}: {}", employeeCode, e.getMessage());
            throw new BusinessException(ErrorCode.WRONG_PASSWORD, "Failed to change password");
        }
    }
    @Override
    @Transactional(readOnly = true)
    public List<UserManagementDTO> getAllUsersForAdmin() {
        // 1. Lấy tất cả users
        List<Users> users = usersRepository.findAll();

        // 2. Convert sang DTO bằng Mapper
        return users.stream()
                .map(UserManagementMapper::toDTO)
                .collect(Collectors.toList());
    }

    @Override
    @Transactional
    public UpdateUserResponseDTO updateUser(String userId, UpdateUserDTO request) {
        try {
            log.info("Updating user with ID: {}", userId);

            // 1. TÌM USER
            Users user = usersRepository.findById(userId)
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "User not found with ID: " + userId));

            // 2. CẬP NHẬT THÔNG TIN CƠ BẢN
            if (request.getFullName() != null && !request.getFullName().trim().isEmpty()) {
                user.setFullName(request.getFullName().trim());
            }

            // 3. CẬP NHẬT EMAIL (kiểm tra tính duy nhất)
            if (request.getEmail() != null && !request.getEmail().trim().isEmpty()) {
                String newEmail = request.getEmail().trim();
                if (!newEmail.equals(user.getEmail()) && 
                    usersRepository.findByEmail(newEmail).isPresent()) {
                    throw new BusinessException(ErrorCode.INVALID_INPUT, 
                            "Email already exists in the system");
                }
                user.setEmail(newEmail);
            }

            // 4. CẬP NHẬT SĐT (kiểm tra tính duy nhất)
            if (request.getPhoneNumber() != null && !request.getPhoneNumber().trim().isEmpty()) {
                String newPhone = request.getPhoneNumber().trim();
                if (!newPhone.equals(user.getPhoneNumber()) && 
                    usersRepository.existsByPhoneNumber(newPhone)) {
                    throw new BusinessException(ErrorCode.INVALID_INPUT, 
                            "Phone number already exists in the system");
                }
                user.setPhoneNumber(newPhone);
            }

            // 5. CẬP NHẬT POSITION (phòng ban)
            if (request.getPositionName() != null && !request.getPositionName().trim().isEmpty()) {
                Positions position = positionRepository.findByName(request.getPositionName())
                        .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND, 
                                "Position not found: " + request.getPositionName()));
                user.setPosition(position);
            }

            // 6. CẬP NHẬT DEPARTMENT & JOB LEVEL
            if (request.getDepartmentName() != null && !request.getDepartmentName().trim().isEmpty()) {
                Department department = departmentRepository.findByName(request.getDepartmentName())
                        .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND, 
                                "Department not found: " + request.getDepartmentName()));
                // Lưu ý: Bảng Users không có trực tiếp department, nó được lấy qua Position/JobLevel
                // Nên ta cập nhật qua JobLevel nếu có
            }

            // 7. CẬP NHẬT JOB LEVEL
            if (request.getLevelName() != null && !request.getLevelName().trim().isEmpty()) {
                Department department = user.getPosition() != null ? 
                    user.getPosition().getDepartment() : null;
                Positions position = user.getPosition();

                if (department != null && position != null) {
                    JobLevel jobLevel = jobLevelRepository
                            .findByDepartmentAndPositionAndLevelNameIgnoreCase(
                                    department,
                                    position,
                                    request.getLevelName().trim())
                            .orElseThrow(() -> new BusinessException(ErrorCode.CATEGORY_NOT_FOUND, 
                                    "Job level not found: " + request.getLevelName()));
                    user.setJobLevel(jobLevel);
                }
            }

            user.setUpdatedAt(LocalDateTime.now());
            Users updatedUser = usersRepository.save(user);

            log.info(" User updated successfully: {}", userId);

            return UpdateUserResponseDTO.builder()
                    .userId(updatedUser.getUserId())
                    .employeeCode(updatedUser.getEmployeeCode())
                    .fullName(updatedUser.getFullName())
                    .email(updatedUser.getEmail())
                    .phoneNumber(updatedUser.getPhoneNumber())
                    .positionName(updatedUser.getPosition() != null ? 
                            updatedUser.getPosition().getName() : null)
                    .departmentName(updatedUser.getPosition() != null && 
                            updatedUser.getPosition().getDepartment() != null ?
                            updatedUser.getPosition().getDepartment().getName() : null)
                    .levelName(updatedUser.getJobLevel() != null ? 
                            updatedUser.getJobLevel().getLevelName() : null)
                    .status(updatedUser.getStatus())
                    .message("User updated successfully")
                    .build();

        } catch (BusinessException e) {
            log.error("Business error during user update: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            log.error("Error updating user {}: {}", userId, e.getMessage());
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Failed to update user");
        }
    }

    @Override
    @Transactional
    public UpdateUserResponseDTO disableUser(String userId) {
        try {
            log.info("Disabling user with ID: {}", userId);

            // 1. TÌM USER
            Users user = usersRepository.findById(userId)
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "User not found with ID: " + userId));

            // 2. KIỂM TRA USER KHÔNG PHẢI ADMIN
            if (user.getRole().name().equals("ADMIN")) {
                throw new BusinessException(ErrorCode.UNAUTHORIZED, 
                        "Cannot disable admin user");
            }

            // 3. KIỂM TRA TRẠNG THÁI HIỆN TẠI
            if (user.getStatus() == Status.BANNED) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, 
                        "User is already disabled");
            }

            // 4. VÔ HIỆU HÓA NGƯỜI DÙNG
            user.setStatus(Status.BANNED);
            user.setUpdatedAt(LocalDateTime.now());
            Users disabledUser = usersRepository.save(user);

            log.info(" User disabled successfully: {}", userId);

            return UpdateUserResponseDTO.builder()
                    .userId(disabledUser.getUserId())
                    .employeeCode(disabledUser.getEmployeeCode())
                    .fullName(disabledUser.getFullName())
                    .email(disabledUser.getEmail())
                    .phoneNumber(disabledUser.getPhoneNumber())
                    .positionName(disabledUser.getPosition() != null ? 
                            disabledUser.getPosition().getName() : null)
                    .departmentName(disabledUser.getPosition() != null && 
                            disabledUser.getPosition().getDepartment() != null ?
                            disabledUser.getPosition().getDepartment().getName() : null)
                    .status(disabledUser.getStatus())
                    .message("User disabled successfully")
                    .build();

        } catch (BusinessException e) {
            log.error("Business error during user disable: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            log.error("Error disabling user {}: {}", userId, e.getMessage());
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Failed to disable user");
        }
    }

    @Override
    @Transactional
    public UpdateUserResponseDTO enableUser(String userId) {
        try {
            log.info("Enabling user with ID: {}", userId);

            // 1. TÌM USER
            Users user = usersRepository.findById(userId)
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "User not found with ID: " + userId));

            // 2. KIỂM TRA TRẠNG THÁI HIỆN TẠI
            if (user.getStatus() == Status.ACTIVATED) {
                throw new BusinessException(ErrorCode.INVALID_INPUT, 
                        "User is already enabled");
            }

            // 3. KÍCH HOẠT NGƯỜI DÙNG
            user.setStatus(Status.ACTIVATED);
            user.setUpdatedAt(LocalDateTime.now());
            Users enabledUser = usersRepository.save(user);

            log.info(" User enabled successfully: {}", userId);

            return UpdateUserResponseDTO.builder()
                    .userId(enabledUser.getUserId())
                    .employeeCode(enabledUser.getEmployeeCode())
                    .fullName(enabledUser.getFullName())
                    .email(enabledUser.getEmail())
                    .phoneNumber(enabledUser.getPhoneNumber())
                    .positionName(enabledUser.getPosition() != null ? 
                            enabledUser.getPosition().getName() : null)
                    .departmentName(enabledUser.getPosition() != null && 
                            enabledUser.getPosition().getDepartment() != null ?
                            enabledUser.getPosition().getDepartment().getName() : null)
                    .status(enabledUser.getStatus())
                    .message("User enabled successfully")
                    .build();

        } catch (BusinessException e) {
            log.error("Business error during user enable: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            log.error("Error enabling user {}: {}", userId, e.getMessage());
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Failed to enable user");
        }
    }

    @Override
    @Transactional
    public UpdateUserResponseDTO deleteUser(String userId) {
        try {
            log.info("Deleting user with ID: {}", userId);

            // 1. TÌM USER
            Users user = usersRepository.findById(userId)
                    .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                            "User not found with ID: " + userId));

            // 2. KIỂM TRA USER KHÔNG PHẢI ADMIN
            if (user.getRole().name().equals("ADMIN")) {
                throw new BusinessException(ErrorCode.UNAUTHORIZED, 
                        "Cannot delete admin user");
            }

            // 3. LƯU THÔNG TIN TRƯỚC KHI XÓA
            String employeeCode = user.getEmployeeCode();
            String fullName = user.getFullName();

            // 4. XÓA TẤT CẢ REFRESH TOKENS CỦA USER TRƯỚC
            refreshTokensRepository.deleteByUsers(user);
            log.info("  Deleted refresh tokens for user: {}", userId);

            // 5. XÓA NGƯỜI DÙNG
            usersRepository.delete(user);

            log.info(" User deleted successfully: {}", userId);

            return UpdateUserResponseDTO.builder()
                    .userId(userId)
                    .employeeCode(employeeCode)
                    .fullName(fullName)
                    .message("User deleted permanently")
                    .build();

        } catch (BusinessException e) {
            log.error("Business error during user delete: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            log.error("Error deleting user {}: {}", userId, e.getMessage());
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Failed to delete user");
        }
    }
}