package org.example.faceattendancesystem.entity;


import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Getter//Tạo phương thức getter(); hiển thị dữ liệu
@Setter// Tạo phương thức setter(); Lưu dữ liệu
@Entity
@Table(name="DEPARTMENTS")
@AllArgsConstructor
@NoArgsConstructor
public class Department {
    /** 1.Nhóm về PK và FK*/
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Id
    @Column(name="id")
    private Long departmentId;


    /** 2. Nhóm thông tin phòng ban */
    @Column(nullable = false)
    private String name;

    @Column(name = "lead_employee_code", length = 30)
    private String leadEmployeeCode;



}
