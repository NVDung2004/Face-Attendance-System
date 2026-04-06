//package org.example.faceattendancesystem.dto;
//
//import jakarta.validation.constraints.*;
//import lombok.Getter;
//import lombok.Setter;
//import org.example.faceattendancesystem.enums.OtType;
//
//import java.time.LocalDateTime;
//
//@Getter
//@Setter
//public class OtRequestCreateDTO {
//
//    // Ngày giờ bắt đầu yêu cầu OT
//    @NotNull(message = "Vui lòng chọn ngày OT")
//    @PastOrPresent(message = "Không được chọn ngày trong quá khứ")  // Chỉ cấm ngày quá khứ, hôm nay được phép!
//    private LocalDateTime requestDate;
//
//    // Số giờ yêu cầu OT
//    @NotNull(message = "Số giờ OT không được để trống")
//    @DecimalMin(value = "0.5", message = "Số giờ yêu cầu tối thiểu là 0.5 giờ")
//    private Float requestHours;
//
//    // ID của người phê duyệt (Approver - Manager/Admin)
//    // Nhân viên gửi lên ID của người quản lý mà họ muốn yêu cầu phê duyệt
////    @NotNull(message = " người phê duyệt không được để trống")
////    private String approverEmail;
//
//    // (Tùy chọn) Lý do yêu cầu OT\
//    @NotNull(message = " Lí do không được để trống")
//    private String reason;
//
//    @NotNull(message = "Loại OT không được để trống")
//    private OtType type;
//}