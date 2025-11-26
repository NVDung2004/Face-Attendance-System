package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.time.LocalDateTime;
@Getter//Tạo phương thức getter(); hiển thị dữ liệu
@Setter// Tạo phương thức setter(); Lưu dữ liệu
@Entity
@Table(name="FACE_VECTOR")
@NoArgsConstructor
@AllArgsConstructor
public class FaceVector {

    /** 1. Nhóm PK và FK */
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Id
    private Long id;
    @ManyToOne
    @JoinColumn(name="user_id")
    private Users users;

    /** 2. Xử lý vector sau khi face embedding */
    /**
     * Lưu vector mặt sau khi face được check-in:
     * - Mỗi vector có 128 đặc trưng (float[128])
     * - DB không lưu trực tiếp float[] được -> serialize sang byte[]
     * - byte[] lưu nhị phân -> tiết kiệm bộ nhớ, query nhanh hơn
     * - Khi load lại -> deserialize byte[] -> float[128] để so sánh
     */
    @Lob
    @Column(columnDefinition = "BLOB")
    private byte[] facevector;

    /** 3. Nhóm thời gian */
    private LocalDateTime created_at;
}
