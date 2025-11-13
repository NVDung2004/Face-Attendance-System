package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.OtRequests;
import org.example.faceattendancesystem.entity.Users;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface OtRequestsRepository extends JpaRepository<OtRequests, Long> {


     //Tìm tất cả các yêu cầu OT được tạo bởi một User cụ thể (Requester).
    List<OtRequests> findAllByUser(Users user);

    /**
     * Tìm tất cả các yêu cầu OT mà một Approver cụ thể cần duyệt hoặc đã duyệt.
     * @param approver Entity Users của người phê duyệt
     * @return Danh sách OtRequests
     */
    List<OtRequests> findAllByApprover(Users approver);

    /**
     * Tìm tất cả các yêu cầu OT theo trạng thái (Ví dụ: PENDING, APPROVED, REJECTED).
     * @param status Trạng thái yêu cầu
     * @return Danh sách OtRequests
     */
    List<OtRequests> findAllByStatus(String status);
}