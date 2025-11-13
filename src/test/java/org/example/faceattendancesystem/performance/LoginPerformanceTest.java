//package org.example.faceattendancesystem.performance;
//
//import org.example.faceattendancesystem.dto.LoginRequestDTO;
//import org.example.faceattendancesystem.service.UserService;
//import org.junit.jupiter.api.Test;
//import org.springframework.beans.factory.annotation.Autowired;
//import org.springframework.boot.test.context.SpringBootTest;
//
//import java.util.concurrent.ExecutorService;
//import java.util.concurrent.Executors;
//import java.util.concurrent.TimeUnit;
//
//@SpringBootTest
//public class LoginPerformanceTest {
//
//    @Autowired
//    private UserService userService;
//
//    @Test
//    void testConcurrentLogin() throws InterruptedException {
//        int totalUsers = 100; // số lượng user login cùng lúc
//        ExecutorService executor = Executors.newFixedThreadPool(20); // 20 thread song song
//
//        long start = System.currentTimeMillis();
//
//        for (int i = 0; i < totalUsers; i++) {
//            int userId = i;
//            executor.submit(() -> {
//                try {
//                    LoginRequestDTO request = new LoginRequestDTO();
//                    request.setLoginId("user" + userId + "@gmail.com"); // giả lập tài khoản
//                    request.setPassword("Password123"); // mật khẩu
//                    userService.login(request);
//                } catch (Exception e) {
//                    System.out.println("❌ Lỗi login user" + userId + ": " + e.getMessage());
//                }
//            });
//        }
//
//        executor.shutdown();
//        executor.awaitTermination(60, TimeUnit.SECONDS);
//
//        long end = System.currentTimeMillis();
//        System.out.println("✅ Test hoàn tất. Tổng thời gian: " + (end - start) + "ms");
//    }
//}
