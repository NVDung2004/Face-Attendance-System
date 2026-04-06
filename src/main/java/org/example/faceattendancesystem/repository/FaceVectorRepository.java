package org.example.faceattendancesystem.repository;

import org.example.faceattendancesystem.entity.FaceVector;
import org.example.faceattendancesystem.entity.Users;
import org.springframework.data.jpa.repository.EntityGraph;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.util.Optional;
import java.util.List;

@Repository
public interface FaceVectorRepository extends JpaRepository<FaceVector, Long> {

    // Tìm tất cả các vector khuôn mặt đã lưu của một User
    List<FaceVector> findAllByUsers(Users users);
    
    //  OPTIMIZED: Eager load với @EntityGraph để tránh N+1 query
    @EntityGraph(attributePaths = {"users"})
    @Query("SELECT fv FROM FaceVector fv")
    List<FaceVector> findAllEagerWithUsers();
    
    @Query("SELECT fv FROM FaceVector fv JOIN FETCH fv.users")
    List<FaceVector> findAllWithUser();
    
    // Kiểm tra xem User này đã có vector nào được lưu chưa
    boolean existsByUsers(Users users);
    void deleteByUsers(Users users);
    Optional<FaceVector> findByUsersAndHasMaskSupportTrue(Users user);

}