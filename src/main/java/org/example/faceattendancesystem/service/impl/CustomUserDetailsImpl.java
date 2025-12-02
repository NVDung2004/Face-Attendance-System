/**
 *Spring Security không hiểu entity Users của bạn chứa gì, nên bạn phải bọc (wrap) entity vào một lớp implement UserDetails (CustomUserDetailsImpl) để dịch thông tin từ entity sang kiểu Spring Security hiểu được
 */
package org.example.faceattendancesystem.service.impl;
import lombok.AllArgsConstructor;
import lombok.NoArgsConstructor;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.Status;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.userdetails.UserDetails;

import java.util.Collection;
import java.util.List;
@AllArgsConstructor

public class CustomUserDetailsImpl implements UserDetails {
    private final Users user;


    public Users getUser() {
        return user; // để lấy object Users gốc nếu cần
    }

    @Override
    //Trả về danh sách quyền của user (ROLE_USER, ROLE_ADMIN)
    public Collection<? extends GrantedAuthority> getAuthorities() {
        // Spring yêu cầu List<GrantedAuthority>
        return List.of(new SimpleGrantedAuthority("ROLE_" + user.getRole().name()));
    }
    
    @Override
    //Trả về password đã mã hóa từ entity
    public String getPassword() {
        return user.getPassword();
    }

    @Override
    //Trả về ID/email/loginId của user
    public String getUsername() {
        return user.getEmail();
    }

    @Override
    public boolean isAccountNonExpired() {
        return true;
    }

    @Override
    public boolean isAccountNonLocked() {
        return true;
    }

    @Override
    public boolean isCredentialsNonExpired() {
        return true;
    }

    @Override
    //Kiểm tra tài khoản active hay không
    public boolean isEnabled() {
        return user.getStatus() == Status.ACTIVATED;
    }
}
