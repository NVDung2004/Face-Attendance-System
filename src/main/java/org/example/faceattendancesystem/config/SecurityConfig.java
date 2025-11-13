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
                .csrf(csrf -> csrf.disable())//Tắt CSRF để tránh lỗi 403 không cần thiết.
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                //Server không lưu session người dùng,mỗi request phải gửi token (JWT) để xác thực lạ
                // SecurityConfig.java (Chỉ khối authorizeHttpRequests)

                .authorizeHttpRequests(auth -> auth

                        //PermitAll() là cho phép chạy thẳnt xuống controller không cần phải qua bước xác thực token
                        // 1. API PUBLIC
                        .requestMatchers("/api/admin/auth/login").permitAll()
                        .requestMatchers("/api/user/auth/login").permitAll()
                        .requestMatchers("/api/auth/**").permitAll()
                        .requestMatchers("/api/user/auth/refresh-token").permitAll()
                        .requestMatchers("/api/admin/auth/refresh-token").permitAll()
                                .requestMatchers("/api/admin/auth/logout").permitAll()
                                .requestMatchers("/api/user/auth/logout").permitAll()

                                //API cho admin
                        .requestMatchers("/api/admin/**").hasRole("ADMIN")
                        .requestMatchers("/api/departments/**").hasRole("ADMIN")
                        .requestMatchers(("/api/admin/positions/**")).hasRole("ADMIN")
                        .requestMatchers(("/api/attendance/admin/register-face")).hasRole("ADMIN")
                                .requestMatchers("/api/admin/ot-requests").hasRole("ADMIN")

                                //API cho Employee
                        .requestMatchers("/api/user/**").hasRole("EMPLOYEE")
                                .requestMatchers("/api/user/ot-requests").hasRole("EMPLOYEE")
                        //API cho cả 2 role
                        .requestMatchers(HttpMethod.GET, "/api/departments/**").hasAnyRole("EMPLOYEE", "ADMIN")
//                        .requestMatchers(HttpMethod.POST,"").hasAnyRole("USER", "ADMIN")
                        // Mọi request còn lại (không nằm trong các quy tắc trên) phải được xác thực
                        .anyRequest().authenticated()
                );

        http.addFilterBefore(jwtAuthenticationFilter, UsernamePasswordAuthenticationFilter.class);
        /**Đoạn này nó sẽ chạy trước, trước khii request được xuống controllers, mục đích check xem token được
         *gán ở header có hợp lệ hay không, nếu hợp lệ sẽ cho phép chạy xuống controller
                */
        return http.build();
    }

    @Bean
    //AuthenticationManager	Xác thực thông tin đăng nhập (gốc của mọi cơ chế auth)
    //AuthenticationConfiguration Cấu hình mặc định chứa sẵn AuthenticationManager
    public AuthenticationManager authenticationManager(AuthenticationConfiguration configuration) throws Exception {
        return configuration.getAuthenticationManager();
    }
}


