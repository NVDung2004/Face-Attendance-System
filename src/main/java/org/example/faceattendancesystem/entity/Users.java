package org.example.faceattendancesystem.entity;
import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;
import org.example.faceattendancesystem.enums.Role;
import org.example.faceattendancesystem.enums.Status;

import java.math.BigDecimal;
import java.time.LocalDateTime;// Dùng để import tạo time/day/month/year
import java.util.ArrayList;
import java.util.List;

@Getter//Tạo phương thức getter(); hiển thị dữ liệu
@Setter// Tạo phương thức setter(); Lưu dữ liệu

@AllArgsConstructor// Tạo ra Constructor có tham số
@NoArgsConstructor// Tạo ra Constructor Không có tham số truyền vào

@Entity// anotation này mục đích là xác định class này là class của schemas
@Table(name = "USERS")// phải ghi khác tên so với class để tránh bị nhầm lẫn khi mà runtime

public class Users {

    /** 1. Nhóm PK & FK */
    @Id //Đánh đấu dòng bên dưới là khoá chính
    @GeneratedValue(strategy = GenerationType.UUID)  //Dùng để xác định đâu là PK (primary key)// Hệ thống tự động sinh số sau khi mỗi record được tạo ra
    @Column(name = "user_id")
    private String userId;
    @ManyToOne(fetch = FetchType.EAGER)// Xác định class mình đang gọi là Many sẽ trỏ đến class mình đang muốn tơií là One, nôm na là Table(đang gọi) Many----One(Table mình đang hướng tới)
    @JoinColumn(name = "position_id")//Tạo khoá ngoại(FK) ở bên class này
    private Positions position;// Gọi objects của class mình đang muốn trỏ đến hay còn có thể goiị là Table

    // Một User có nhiều AttendanceLog
// mappedBy = "user" nghĩa là FK nằm ở bảng AttendanceLog

//    @OneToMany(mappedBy = "user")
//    private List<OtRequests> createdOtRequests;

    @OneToMany(mappedBy = "user", fetch = FetchType.LAZY)
    @JsonIgnore
    // Một User có nhiều bản ghi chấm công.
    // mappedBy = "user" -> khóa ngoại user_id nằm bên bảng AttendanceLog tức là biến tham chiéu mà objects của bên attend đang trỏ tới để lấy PK
    private List<AttendanceLog> attendanceLogs; // Danh sách toàn bộ bản ghi chấm công của User này

    //nếu user check-in/check-out 3 lần, Hibernate sẽ tạo ra 3 object AttendanceLog → attendanceLogs sẽ có 3 phần tử.
//    @OneToMany(mappedBy = "approver")
//    private List<OtRequests> approvedOtRequests;


    /** 2.Nhóm về thông tin đăng nhâp */

    @Column(nullable = true)
    private String password;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false)
    private Role role;

    /** 3.Nhóm về thời gian */
    @Column(name = "created_at", nullable = true)
    private LocalDateTime createdAt;

    @Column(name = "updated_at", nullable = true)

    private LocalDateTime updatedAt;


    /** 4.Nhóm về trạng thái */
    @Column(nullable = false)
    private Status status;


    /** 5.Nhóm về thông tin nhân viên */
    @Column(nullable = false,unique = true)
    private String email;
    @Column(name = "phone_number", unique = true, nullable = false, length = 11)
    private String phoneNumber;
    @Column(name = "full_name", nullable = false, length = 50)
    private String fullName;
    @Column(name = "employee_code", unique = true, nullable = false, length = 30)
    private String employeeCode;
    @Column(name = "hourly_rate", precision = 10, scale = 2, nullable = true)
    private BigDecimal hourlyRate;
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "job_level_id")
    private JobLevel jobLevel;            // Cấp bậc + lương khung lương
//    @Column(name = "current_adjustment_month")
//    private BigDecimal currentAdjustment = BigDecimal.ZERO;
//
//    @Column(name = "current_adjustment_reason")
//    private String currentAdjustmentReason;
//
//    @Column(name = "adjustment_month")
//    private Integer adjustmentMonth;
//
//    @Column(name = "adjustment_year")
//    private Integer adjustmentYear;
//
//    @Column(name = "negotiated_salary", precision = 15, scale = 2)
//    private BigDecimal negotiatedSalary;  // Lương thật sự (có thể khác khung)
@OneToMany(mappedBy = "users", cascade = CascadeType.ALL, fetch = FetchType.LAZY)
private List<FaceVector> faceVectors = new ArrayList<>();
    // 👆 Tên biến là "faceVectors" thì mới có hàm "getFaceVectors()"
}
