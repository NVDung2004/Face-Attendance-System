package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDateTime;

@Getter
@Setter
@Entity
@Table(name = "FACE_VECTOR", indexes = {
        @Index(name = "idx_face_vector_user_id", columnList = "user_id"),
        @Index(name = "idx_face_vector_mask_support", columnList = "user_id, has_mask_support")
})@NoArgsConstructor
@AllArgsConstructor
@Builder

public class FaceVector {

    /** 1. Nhóm PK và FK */
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Id
    private Long id;

    @ManyToOne
    @JoinColumn(name="user_id")
    private Users users;

    /** 2. Xử lý vector sau khi face embedding */
    @Lob
    @Column(columnDefinition = "BLOB")
    private byte[] facevector;

    @Lob
    @Column(name = "upper_face_vector", columnDefinition = "BLOB")
    private byte[] upperFaceVector;

    @Column(name = "has_mask_support", nullable = false)
    private Boolean hasMaskSupport = false;

    /** 3. Nhóm thời gian */
    private LocalDateTime created_at;
}