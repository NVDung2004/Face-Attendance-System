package org.example.faceattendancesystem.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.example.faceattendancesystem.enums.OtRequestStatus;

import java.time.LocalDateTime;

@Entity
@Table(name="OT_REQUESTS")
@NoArgsConstructor
@AllArgsConstructor
@Getter//Tạo phương thức getter(); hiển thị dữ liệu
@Setter// Tạo phương thức setter(); Lưu dữ liệu
public class OtRequests {

    /** 1.Nhóm về PK và FK*/
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Id
    private Long ot_request_id;
    @ManyToOne
    @JoinColumn(name = "user_id") // FK trỏ tới PK của Users
    private Users user; // người tạo yêu cầu OT

    @ManyToOne
    @JoinColumn(name = "approver_id") // FK trỏ tới PK của Users
    private Users approver; // người phê duyệt OT khai báo khác objects để không bị trùng với FK khác cùng bảng


    /** 2.Nhóm về thời gian */
    private LocalDateTime request_date;
    private Float request_hours;
    private LocalDateTime created_at;


    /** 3.Nhóm về tình trạng */
    @Enumerated(EnumType.STRING)
    private OtRequestStatus status;

    @Column(nullable = false)
    private String reason;
}
