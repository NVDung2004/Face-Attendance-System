package org.example.faceattendancesystem.config;

import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.Role;
import org.example.faceattendancesystem.enums.Status;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.crypto.password.PasswordEncoder;

@Configuration
public class AdminSeeder {

    @Bean
    CommandLineRunner createAdmin(UsersRepository usersRepository, PasswordEncoder passwordEncoder) {
        return args -> {
            String adminEmail = "admin@company.com";

            // Kiểm tra nếu admin chưa tồn tại
            if (usersRepository.findByEmail(adminEmail).isEmpty()) {
                Users admin = new Users();
                admin.setEmail(adminEmail);
                admin.setFullName("System Administrator");
                admin.setPassword(passwordEncoder.encode("Admin123!")); // đổi mật khẩu tùy ý
                admin.setRole(Role.ADMIN);
                admin.setStatus(Status.ACTIVATED);
                admin.setEmployeeCode("ADMIN001"); // code tùy chọn
                admin.setPhoneNumber("09333221965");
                usersRepository.save(admin);
                System.out.println("Admin account created: " + adminEmail);
            } else {
                System.out.println("Admin account already exists: " + adminEmail);
            }
        };
    }
}
