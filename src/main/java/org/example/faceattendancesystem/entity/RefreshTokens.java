package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.Scanner;
@Getter//Tạo phương thức getter(); hiển thị dữ liệu
@Setter// Tạo phương thức setter(); Lưu dữ liệu
@Entity
@Table(name="REFRESH_TOKENS")
@NoArgsConstructor
@AllArgsConstructor
public class RefreshTokens {
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Id
    @Column(name = "refresh_token_id")
    private Long refreshTokenId;

    @ManyToOne
    @JoinColumn(name="user_id")
    private Users users;

    @Column(nullable = false,unique = true)
    private String token;

    private LocalDateTime expiry_date;
    private Boolean is_revoked;


}
