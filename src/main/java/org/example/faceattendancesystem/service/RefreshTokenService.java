package org.example.faceattendancesystem.service;

import org.example.faceattendancesystem.entity.RefreshTokens;

public interface RefreshTokenService {
    RefreshTokens createRefreshToken(String userId);
    void revokeToken(String token);
    RefreshTokens verifyRefreshToken(String token);
}
