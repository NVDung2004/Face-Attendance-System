package org.example.faceattendancesystem.entity;
import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.util.List;

@Getter//Tạo phương thức getter(); hiển thị dữ liệu
@Setter// Tạo phương thức setter(); Lưu dữ liệu
@AllArgsConstructor// Tạo ra Constructor có tham số
@NoArgsConstructor// Tạo ra Constructor Không có tham số truyền vào
@Entity// anotation này mục đích là xác định class này là class của schemas
@Table(name="POSITIONS")// phải ghi khác tên so với class để tránh bị nhầm lẫn khi mà runtime
public class Positions {

    /** 1. Nhóm PK & FK */
    @GeneratedValue(strategy = GenerationType.IDENTITY) //Dùng để xác định đâu là PK (primary key)// Hệ thống tự động sinh số sau khi mỗi record được tạo ra(vd lúc này PK=1)
    @Id //Đánh đấu dòng bên dưới là khoá chính
    @Column(name="position_id")
    private Long positionId;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name="department_id")
    private Department department;
    // Trong entity Positions.java
//    @Enumerated(EnumType.STRING)
//    @Column(name = "position_code", unique = true, nullable = false)
//    private Position code;
    @OneToMany(mappedBy = "position", fetch = FetchType.LAZY)
    @JsonIgnore
    private List<Users> users;

    /** 2. Nhóm thông tin */
    @Column(nullable = false)
    private String name;



}
