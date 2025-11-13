package org.example.faceattendancesystem.security;

import io.github.cdimascio.dotenv.Dotenv;
import io.jsonwebtoken.*;
import io.jsonwebtoken.security.Keys;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.Role;
import org.springframework.stereotype.Component;

import java.nio.charset.StandardCharsets;
import java.security.Key;
import java.util.Date;

@Component//tự động tạo bean và lưu nó trong ApplicationContext để những chỗ khác có thể dùng
public class JwtTokenProvider {
    private final Dotenv dotenv = Dotenv.load();
    private final String jwtSecret = dotenv.get("JWT_SECRET");
    private final long jwtExpiration = Long.parseLong(dotenv.get("JWT_EXPIRATION"));

    private Key getSigningKey() {
        // Chuyển String secret thành Key chuẩn
        return Keys.hmacShaKeyFor(jwtSecret.getBytes(StandardCharsets.UTF_8));
    }

    /**
     * method này đùng để Tạo ra một JWT token mới
     */
    public String generateToken(Users user) {
        String role = user.getRole().name();

        Date now = new Date();//lấy thời điểm hiện tại.
        Date expiryDate = new Date(now.getTime() + jwtExpiration); //Tính toán thời điểm hết hạn token
        return Jwts.builder()
                .setSubject(user.getEmail())//phần “subject” là dữ liệu định danh
                .claim("role", role)
                .setIssuedAt(now)//lưu thời điểm token được phát hành.
                .setExpiration(expiryDate)//lưu thời điểm token hết hạn
                .signWith(getSigningKey(), SignatureAlgorithm.HS512)//ký token bằng thuật toán HS512+ chuỗi bí mật
                .compact();//dựa voà những dữ kiện trên sẽ làm ra hoàn chỉnh chuỗi token ví dụ như là eyJhbGciOiJIUzUxMiJ9
    }

    /**
     * method này đùng để Giải mã token
     */
    public String getUsernameFromJWT(String token) {
        Claims claims = Jwts.parser()//khởi tạo parser để đọc token.
                .setSigningKey(getSigningKey())//xác thực token bằng cùng “secret key” đã ký lúc đầu.
                .parseClaimsJws(token)//đọc token và kiểm tra tính hợp lệ (chữ ký đúng không, token có bị thay đổi không).
                .getBody();//lấy phần “payload” của JWT (chứa thông tin như subject, issuedAt, expiration, v.v).
        return claims.getSubject();//trả lại “subject” (username).
    }

    /**
     * method này đùng để Kiểm tra token có hợp lệ hay không
     */
    public boolean validateToken(String authToken) {
        try {
            Jwts.parserBuilder()
                    .setSigningKey(getSigningKey()) // dùng Key
                    .build()
                    .parseClaimsJws(authToken);
            return true;
        } catch (JwtException ex) {
            return false;
        }
    }
}
