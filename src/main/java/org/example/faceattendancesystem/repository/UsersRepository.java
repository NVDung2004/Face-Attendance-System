package org.example.faceattendancesystem.repository;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.enums.Role;
import org.example.faceattendancesystem.enums.Status;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;
import java.util.Set;

@Repository
public interface UsersRepository extends JpaRepository<Users, String> {
    /**
     * Interface này kế thừa (extends) JpaRepository để nhận toàn bộ CRUD methods.
     * Không dùng class vì nếu là class thì phải tự implement CRUD,
     * trong khi Spring Data JPA sẽ tạo proxy runtime để tự implement phần đó.
     */
    //List<T>: khi quan tâm thứ tự, có thể trùng lặp, hoặc cần lấy dữ liệu theo page / pageable.
    //Set<T>: khi chỉ cần unique, thứ tự không quan trọng.

    /**1.Kiểm tra emal có tồn tại trong db không */
//    boolean exist(String email);// kiểu dữ liệu boolean, method Email này sử dụng được do class ẩn đã được inmplent từ interface JPA




// Lấy tất cả Users có role nhất định từ DB, trả về List.
// Nếu không có record nào thì List sẽ rỗng.
    List<Users> findAllByRole(String role);

    @Query("SELECT u FROM Users u WHERE u.userId = :loginId OR u.email = :loginId OR u.phoneNumber = :loginId OR u.employeeCode = :loginId")
    Optional<Users> findByUserIdOrEmailOrPhoneOrEmployeeCode(@Param("loginId") String loginId);

    @Query("SELECT u FROM Users u WHERE u.email = :loginId OR u.phoneNumber= :loginId OR u.employeeCode = :loginId")
    Optional<Users> findByLoginId(@Param("loginId") String loginId);//LoginId Này nó sẽ thay thế cho cái loginid trong query giả sử email=dung@gmail.com
    Optional<Users> findById( String userId);
    /**2.Kiểm tra emal có tồn tại trong db không từ đó mang objects của table đó trả về cho service nếu không có sẽ trả về không có dữ liuệ */
    // ở đây là biến tham chiếu user sẽ được gán giá trị objects Optional.of(User) nếu email hợp lệ nếu ko hợp lệ thì Optinal sẽ giúp ta trả về không có giá trị để tránh tường họp nullofpointer
    Optional<Users> findByEmail(String email);
    boolean existsByPhoneNumber(String phoneNumber);
    Optional<Users> findByEmployeeCode(String employeeCode);
    List<Users> findByRole(Role role);
    boolean existsByEmployeeCode(String employeeCode);
    Page<Users> findAllByStatus(Status status, Pageable pageable);
    @Query("SELECT u FROM Users u WHERE u.email = :principal OR u.employeeCode = :principal")
    Optional<Users> findByEmailOrEmployeeCode(@Param("principal") String principal);
}
