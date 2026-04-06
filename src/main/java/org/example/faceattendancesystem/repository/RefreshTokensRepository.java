package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.RefreshTokens;
import org.example.faceattendancesystem.entity.Users;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.Optional;

@Repository
public interface RefreshTokensRepository extends JpaRepository<RefreshTokens, Long> {
    Optional<RefreshTokens> findByToken(String token);
    boolean existsByToken(String token);
    void deleteByUsers(Users user);
}
