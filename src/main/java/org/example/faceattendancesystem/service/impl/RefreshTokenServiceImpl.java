package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.entity.RefreshTokens;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.repository.RefreshTokensRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.RefreshTokenService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.UUID;

@Service

public class RefreshTokenServiceImpl implements RefreshTokenService {
    private LocalDateTime expiry_date;
    @Autowired
    private RefreshTokensRepository refreshTokensRepository;
    @Autowired
    private UsersRepository usersRepository;

    @Override
    public RefreshTokens createRefreshToken(String userId) {
        Users user = usersRepository.findByLoginId(userId)
                .orElseThrow(() -> new RuntimeException("User not found"));

        RefreshTokens refreshToken = new RefreshTokens();// tạo objects refreshToken mới
        refreshToken.setUsers(user);// Gán user vừa tìm được vào refreshToken để biết token này thuộc về user nào
        refreshToken.setToken(UUID.randomUUID().toString()); // tạo token random
        refreshToken.setExpiry_date(LocalDateTime.now().plusDays(30)); // expiry 30 ngày, có giờ luôn
        refreshToken.setIs_revoked(false);// đánh dấu refresh token này là còn hiệu lực

        return refreshTokensRepository.save(refreshToken); // Lưu token vào database và trả về đối tượng vừa lưu
    }

    @Override
    public RefreshTokens verifyRefreshToken(String token) {
        RefreshTokens refreshToken = refreshTokensRepository.findByToken(token)// tìm refresh token trong database
                .orElseThrow(() -> new BusinessException(ErrorCode.REFRESH_TOKEN_NOT_FOUND));

        if (refreshToken.getIs_revoked())
            throw new BusinessException(ErrorCode.REFRESH_TOKEN_REVOKED);// checkk tokken thu hồi hay chưa
        if (refreshToken.getExpiry_date().isBefore(LocalDateTime.now()))
            throw new BusinessException(ErrorCode.REFRESH_TOKEN_EXPIRED);
        // check xem token hết hạn hay chưa
        return refreshToken;
    }

    @Override
    public void revokeToken(String token) {
        RefreshTokens refreshToken = refreshTokensRepository.findByToken(token)
                .orElseThrow(() -> new BusinessException(ErrorCode.REFRESH_TOKEN_NOT_FOUND));
        refreshToken.setIs_revoked(true);
        refreshTokensRepository.save(refreshToken);
    }
}
