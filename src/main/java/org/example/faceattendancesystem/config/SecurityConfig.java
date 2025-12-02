package org.example.faceattendancesystem.config;

import org.example.faceattendancesystem.security.JwtAuthenticationFilter;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.authentication.configuration.AuthenticationConfiguration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

@Configuration// xác định đây là file config
public class SecurityConfig {
    @Autowired
    private JwtAuthenticationFilter jwtAuthenticationFilter;
@Bean // Tạo object và đăng ký trong container (Spring quản lý vòng đời).
    public PasswordEncoder passwordEncoder(){
        return new BCryptPasswordEncoder();
    }

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
                .csrf(csrf -> csrf.disable())
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth

                        // ============ PUBLIC API ============
                        .requestMatchers("/api/auth/**").permitAll()
                        .requestMatchers("/api/admin/auth/login").permitAll()
                        .requestMatchers("/api/user/auth/login").permitAll()
                        .requestMatchers("/api/attendance/process").permitAll()
                        .requestMatchers("/api/attendance/shift-time").permitAll()
                        .requestMatchers("/api/attendance/today-summary").permitAll()           // Màn hình lớn ở cổng – ai cũng xem được
                        .requestMatchers("/api/attendance/public/dashboard").permitAll()
                                .requestMatchers("/api/payroll/health").permitAll()

                                // ============ EMPLOYEE API ============
                        .requestMatchers("/api/user/**").hasRole("EMPLOYEE")
                        .requestMatchers("/api/user/ot-requests").hasRole("EMPLOYEE")
                        .requestMatchers("/api/user/auth/change-password").hasRole("EMPLOYEE")
                        // Leave request (EMPLOYEE)
                        .requestMatchers(HttpMethod.POST, "/api/leave/request").hasRole("EMPLOYEE")
                        .requestMatchers(HttpMethod.GET, "/api/leave/my-leaves").hasRole("EMPLOYEE")
                        // ============ PAYROLL API ============
                        .requestMatchers(HttpMethod.GET, "/api/payroll/my-salary").hasAnyRole("EMPLOYEE", "ADMIN") // Nhân viên xem lương của mình
                        .requestMatchers(HttpMethod.GET, "/api/payroll/{employeeCode}").hasRole("ADMIN")             // Admin xem lương 1 nhân viên
                        .requestMatchers(HttpMethod.GET, "/api/payroll/all").hasRole("ADMIN")                        // Admin xem bảng lương toàn công ty
                        .requestMatchers(HttpMethod.POST, "/api/payroll/adjust").hasRole("ADMIN")                        // Admin xem bảng lương toàn công ty

                                // Health check
                        // ============ ADMIN API ============
                        .requestMatchers("/api/admin/**").hasRole("ADMIN")
                        .requestMatchers("/api/departments/**").hasRole("ADMIN")
                        .requestMatchers("/api/admin/positions/**").hasRole("ADMIN")
                        .requestMatchers("/api/admin/auth/change-password").hasRole("ADMIN")
                        .requestMatchers("/api/admin/auth/reset-password").hasRole("ADMIN")
                        .requestMatchers(HttpMethod.GET, "/api/attendance/admin/shift-time").hasRole("ADMIN")
                                // Attendance Admin"EMPLOYEE", "ADMIN
                        .requestMatchers("/api/attendance/admin/register-face").hasRole("ADMIN")
                        .requestMatchers("/api/attendance/admin/reset").hasRole("ADMIN")
                        .requestMatchers("/api/attendance/admin/set-shift-time").hasRole("ADMIN")
                        .requestMatchers("/api/attendance/admin/override").hasRole("ADMIN")
                        .requestMatchers("/api/attendance/admin/delete-log").hasRole("ADMIN")
                        .requestMatchers("/api/attendance/admin/logs").hasRole("ADMIN")
                        .requestMatchers("/api/attendance/admin/logs/**").hasRole("ADMIN")
                                // ============ OT REQUEST - EMPLOYEE ============
                                .requestMatchers(HttpMethod.POST,   "/api/user/ot-requests").hasRole("EMPLOYEE")
                                .requestMatchers(HttpMethod.GET,    "/api/user/ot-requests").hasRole("EMPLOYEE")

                                // ============ OT REQUEST - ADMIN ============
                                .requestMatchers("/api/admin/ot-requests").hasRole("ADMIN")
                                .requestMatchers("/api/admin/ot-requests/**").hasRole("ADMIN")  // Bao gồm cả /{id} và các endpoint con sau này
                        // THÊM: Leave admin
                        .requestMatchers("/api/leave/pending").hasRole("ADMIN")
                        .requestMatchers("/api/leave/approve/**").hasRole("ADMIN")
                        .requestMatchers("/api/leave/reject/**").hasRole("ADMIN")
                        .requestMatchers("/api/leave/employee/**").hasRole("ADMIN")
                        .requestMatchers("/api/leave/by-date/**").hasRole("ADMIN")

                        // OT Admin
                        .requestMatchers("/api/admin/ot-requests").hasRole("ADMIN")

                        // ============ BOTH ROLES ============
                        .requestMatchers(HttpMethod.GET, "/api/departments/**").hasAnyRole("EMPLOYEE", "ADMIN")
                .requestMatchers(HttpMethod.GET, "/api/departments/**").hasAnyRole("EMPLOYEE", "ADMIN")

                // ============ ALL OTHER REQUESTS ============
                        .anyRequest().authenticated()
                );

        http.addFilterBefore(jwtAuthenticationFilter, UsernamePasswordAuthenticationFilter.class);

        return http.build();
    }

    @Bean
    //AuthenticationManager	Xác thực thông tin đăng nhập (gốc của mọi cơ chế auth)
    //AuthenticationConfiguration Cấu hình mặc định chứa sẵn AuthenticationManager
    public AuthenticationManager authenticationManager(AuthenticationConfiguration configuration) throws Exception {
        return configuration.getAuthenticationManager();
    }
}


