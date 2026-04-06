package org.example.faceattendancesystem.service;

import org.example.faceattendancesystem.entity.Users;
import java.util.List;

public interface FaceService {
    void registerFaceVector(String employeeCode, String faceVectorBase64);
    void registerFaceVectorWithMask(String employeeCode, String faceVectorBase64, String upperFaceVector);
    boolean verifyFaceVector(Users user, byte[] newFaceVectorBytes);
    Users findUserByFaceVector(byte[] inputFaceVectorBytes);
    /**
     * Xoá toàn bộ face vector của user theo employeeCode
     */
    void deleteFaceVectorByEmployeeCode(String employeeCode);
}