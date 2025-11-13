package org.example.faceattendancesystem.service;
//CustomUserDetailsService này là cầu nối giữa Spring Security và database
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.impl.CustomUserDetailsImpl;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;

@Service
public class CustomUserDetailsService implements UserDetailsService {

    @Autowired
    private UsersRepository userRepository;

    @Override
    public UserDetails loadUserByUsername(String username) throws UsernameNotFoundException {
        Users user = userRepository.findByLoginId(username)
                .orElseThrow(() -> new UsernameNotFoundException("User not found with username: " + username));
        return new CustomUserDetailsImpl(user);
    }
}