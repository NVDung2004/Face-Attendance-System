package org.example.faceattendancesystem.security;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;
import java.io.IOException;

@Component
public class JwtAuthenticationFilter extends OncePerRequestFilter {//
    //Mỗi request HTTP gửi vào server, filter này sẽ chạy đúng 1 lần để kiểm tra xem:
     //“Request này có kèm token JWT hợp lệ hay không
    @Autowired
    private JwtTokenProvider tokenProvider;

    @Autowired
    private UserDetailsService userDetailsService;

    @Override
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain filterChain)
            throws ServletException, IOException {
        //client gửi thì reuest tokken dó dag như sau: Authorization: Bearer <jwt_token>
        String header = request.getHeader("Authorization");
        System.out.println("Authorization header: " + header);
        if (header != null && header.startsWith("Bearer ")) {//check xem header có yêu cầu là authorizatiion có đúng yêu cầ ko, và header phải yêu cầu thê mlà Bearer+jwt body
            String token = header.substring(7);//cắt chuôi token ra nghĩa là bỏ Bearer còn mỗi body jwt ví dụ:Bearer eyJhb ->eyJhb
            System.out.println("Extracted JWT token: " + token);
            if (tokenProvider.validateToken(token)) {//Nếu thời hạn token coòn sống
                String email = tokenProvider.getUsernameFromJWT(token);//Giải mã token lấy username

                UserDetails userDetails = userDetailsService.loadUserByUsername( email); //Lấy thông tin người dùng từ DB
                UsernamePasswordAuthenticationToken authentication =
                        new UsernamePasswordAuthenticationToken(userDetails, null, userDetails.getAuthorities());//Tạo ra một Authentication object chứa thông tin user và quyền
                SecurityContextHolder.getContext().setAuthentication(authentication);// khi mà gọi sẽ ra thông tin của user sau khi xác nhận token
                System.out.println("Authentication set in SecurityContextHolder");
            }
            else {
                System.out.println("Invalid or expired JWT token");
            }

        }
        else {
            System.out.println("No Bearer token found in header");
        }
        filterChain.doFilter(request, response);
        //pass request xuống filter tiếp theo chẳng hạn là Authorization logic  bao gồm là permitAll(), hasRole(),
        //|           |
        }
}
