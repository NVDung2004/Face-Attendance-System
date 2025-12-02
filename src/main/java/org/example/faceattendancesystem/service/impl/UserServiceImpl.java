package org.example.faceattendancesystem.service.impl;
import org.example.faceattendancesystem.dto.LoginRequestDTO;
import org.example.faceattendancesystem.dto.LoginResponeDTO;
import lombok.extern.slf4j.Slf4j;
import org.example.faceattendancesystem.dto.RegisterRequestDTO;
import org.example.faceattendancesystem.dto.RegisterResponeDTO;
import org.example.faceattendancesystem.entity.Department;
import org.example.faceattendancesystem.entity.JobLevel;
import org.example.faceattendancesystem.entity.Positions;
import org.example.faceattendancesystem.enums.Role;
import org.example.faceattendancesystem.enums.Status;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.mapper.RegisterMapper;
import org.example.faceattendancesystem.repository.DepartmentRepository;
import org.example.faceattendancesystem.repository.JobLevelRepository;
import org.example.faceattendancesystem.repository.PositionRepository;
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

import java.math.BigDecimal;
import java.time.LocalDateTime;


@Slf4j
@Service//Tự động scan, tạo bean nên khi khai báo mình sẽ tạo ra 1 objects lưu vào container khi muốn sử dụng objects của repo thì @autowired theo đug kiểu dữ liệu đó là sẽ moi objects đó ra được
public class UserServiceImpl implements UserService {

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
    @Override // khi implenments từ file service phải overide method do method đang là abstract
    public LoginResponeDTO login(LoginRequestDTO request) {
        //tạo object Spring dùng tạm để giữ thông tin đăng nhập.
        var authToken = new UsernamePasswordAuthenticationToken(
                request.getLoginId(), // username (email / sdt / mã nhân viên)
                request.getPassword() //  password
        );
        // Gọi AuthenticationManager để xác thực
        Authentication authentication = authenticationManager.authenticate(authToken);
        CustomUserDetailsImpl details = (CustomUserDetailsImpl) authentication.getPrincipal();//ép chuôi bên vế phải thành dạng objects CustomUserDetailsImpl
        //->CustomUserDetailsImpl details=CustomUserDetailsImpl Usersdetail;
        Users user = details.getUser();
        String token = jwtTokenProvider.generateToken(user);
        LoginResponeDTO response = UserMapper.toLoginResponseDTO(user, token);// gắn những giá trị từ entity(table) qua cho responseDTO của mapper nhằm khai báo những filed cần thiết trả vêf repsonse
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

        // ===== 3. LOAD JOB LEVEL (nếu có nhập levelName) =====
        JobLevel jobLevel = null;
        if (request.getLevelName() != null && !request.getLevelName().trim().isEmpty()) {
            jobLevel = jobLevelRepository
                    .findByDepartmentAndPositionAndLevelNameIgnoreCase(
                            department,
                            position,
                            request.getLevelName().trim()
                    )
                    .orElseThrow(() -> new BusinessException(
                            ErrorCode.CATEGORY_NOT_FOUND,
                            "Không tìm thấy cấp bậc: " + request.getLevelName()
                    ));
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

            // Nếu không nhập lương riêng → dùng lương khung
            if (request.getNegotiatedSalary() == null || request.getNegotiatedSalary().trim().isEmpty()) {
                user.setNegotiatedSalary(jobLevel.getBaseSalary());
            }
        }

        // ===== 6. LƯƠNG THỎA THUẬN (nếu có) =====
        if (request.getNegotiatedSalary() != null && !request.getNegotiatedSalary().trim().isEmpty()) {
            try {
                BigDecimal salary = new BigDecimal(
                        request.getNegotiatedSalary().replaceAll("[^0-9]", "")
                );
                user.setNegotiatedSalary(salary);
            } catch (Exception e) {
                throw new RuntimeException("Lương không hợp lệ");
            }
        }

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

            // Validate new password
            if (newPassword == null || newPassword.length() < 6) {
                throw new BusinessException(ErrorCode.INVALID_INPUT,
                        "Password must be at least 6 characters");
            }

            // Hash new password
            String hashedPassword = passwordEncoder.encode(newPassword);
            user.setPassword(hashedPassword);
            user.setUpdatedAt(LocalDateTime.now());

            usersRepository.save(user);

            log.info("✓ Password reset successful for employee: {}", employeeCode);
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

            // Validate new password
            if (newPassword == null || newPassword.length() < 6) {
                throw new BusinessException(ErrorCode.INVALID_INPUT,
                        "New password must be at least 6 characters");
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

            log.info("✓ Password changed successfully for employee: {}", employeeCode);
            return true;

        } catch (BusinessException e) {
            log.error("Business error during password change: {}", e.getMessage());
            throw e;
        } catch (Exception e) {
            log.error("Error changing password for {}: {}", employeeCode, e.getMessage());
            throw new BusinessException(ErrorCode.WRONG_PASSWORD, "Failed to change password");
        }
    }
}