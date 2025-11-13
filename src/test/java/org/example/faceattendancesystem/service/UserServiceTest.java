//package org.example.faceattendancesystem.service;
//
//import jakarta.transaction.Transactional;
//import org.example.faceattendancesystem.dto.LoginRequestDTO;
//import org.example.faceattendancesystem.dto.LoginResponeDTO;
//import org.example.faceattendancesystem.dto.RegisterRequestDTO;
//import org.example.faceattendancesystem.dto.RegisterResponeDTO;
//import org.example.faceattendancesystem.service.UserService;
//import org.junit.jupiter.api.Assertions;
//import org.junit.jupiter.api.Test;
//import org.springframework.beans.factory.annotation.Autowired;
//import org.springframework.boot.test.context.SpringBootTest;
//
//@SpringBootTest
//@Transactional // giúp rollback dữ liệu sau khi test xong (không ghi vào DB thật)
//
//public class UserServiceTest {
//
//    @Autowired
//    private UserService userService;
//
//    /**
//     * Test đăng ký tài khoản mới
//     */
//    @Test
//    void testRegister() {
//        long start = System.currentTimeMillis();
//
//        RegisterRequestDTO request = new RegisterRequestDTO();
//        request.setFullName("Nguyen Van Test");
//        request.setEmail("testuser_" + System.currentTimeMillis() + "@example.com");
//        request.setPassword("123456");
//        request.setPhoneNumber("0987" + (int) (Math.random() * 10000));
//        request.setDepartmentName("IT");
//        request.setPositionName("Developer");
//
//        RegisterResponeDTO response = userService.register(request);
//
//        long end = System.currentTimeMillis();
//        System.out.println("⏱️ Thời gian thực thi register(): " + (end - start) + " ms");
//        System.out.println("✅ Kết quả: " + response);
//
//        Assertions.assertNotNull(response);
//        Assertions.assertNotNull(response.getEmployeeCode());
//    }
//}