package org.example.faceattendancesystem.config;

import org.example.faceattendancesystem.security.JwtAuthenticationFilter;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.config.annotation.authentication.configuration.AuthenticationConfiguration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.UsernamePasswordAuthenticationFilter;

@Configuration
public class SecurityConfig {

    @Autowired
    private JwtAuthenticationFilter jwtAuthenticationFilter;

    @Bean
    public PasswordEncoder passwordEncoder(){
        return new BCryptPasswordEncoder();
    }

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        http
                .csrf(csrf -> csrf.disable())
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth

                        // =========================================================
                        // 1. PUBLIC / GUEST ACCESS (Không cần token)
                        // =========================================================
                        .requestMatchers(
                                // Authentication/Registration/System checks
                                "/api/auth/**",
                                "/api/admin/auth/login",
                                "/api/user/auth/login",
                                "/error"
                        ).permitAll()

                        // Core Attendance and Shift Time (Public Access)
                        .requestMatchers(
                                "/api/attendance/process",
                                "/api/attendance/shift-time",
                                "/api/attendance/today-summary",
                                "/api/attendance/public/dashboard" // Màn hình lớn ở cổng
                        ).permitAll()


                        // Quyền truy cập chung cho Employee, trừ các API đã cấp quyền cụ thể
                        .requestMatchers("/api/user/**").hasRole("EMPLOYEE")

                        // Quyền xem Profile, Department (cho cả Employee và Admin)
                        .requestMatchers("/api/profile/**").hasAnyRole("EMPLOYEE", "ADMIN")
                        .requestMatchers(HttpMethod.GET, "/api/departments/**").hasAnyRole("EMPLOYEE", "ADMIN")



                        //  NHÓM ADMIN CHUNG: Áp dụng cho các API còn lại (dễ bảo trì hơn)
                        .requestMatchers(
                                "/api/admin/**",
                                "/api/departments/**", // Admin có full quyền Departments
                                "/api/admin/positions/**",

                                // Grouping Attendance Admin APIs
                                "/api/attendance/admin/**"
                        ).hasRole("ADMIN")

                        // =========================================================
                        // 4. ALL OTHER REQUESTS
                        // =========================================================
                        .anyRequest().authenticated() // Mọi request khác đều phải được xác thực (có token)
                );

        http.addFilterBefore(jwtAuthenticationFilter, UsernamePasswordAuthenticationFilter.class);

        return http.build();
    }

    @Bean
    public AuthenticationManager authenticationManager(AuthenticationConfiguration configuration) throws Exception {
        return configuration.getAuthenticationManager();
    }
}