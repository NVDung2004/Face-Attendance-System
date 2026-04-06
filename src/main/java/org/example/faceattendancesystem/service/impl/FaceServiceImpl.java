package org.example.faceattendancesystem.service.impl;

import org.example.faceattendancesystem.entity.FaceVector;
import org.example.faceattendancesystem.entity.Users;
import org.example.faceattendancesystem.exception.BusinessException;
import org.example.faceattendancesystem.exception.ErrorCode;
import org.example.faceattendancesystem.repository.FaceVectorRepository;
import org.example.faceattendancesystem.repository.UsersRepository;
import org.example.faceattendancesystem.service.FaceService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.time.LocalDateTime;
import java.util.Base64;
import java.util.List;

@Service
public class FaceServiceImpl implements FaceService {

    private static final Logger logger = LoggerFactory.getLogger(FaceServiceImpl.class);

    // --- DEPENDENCIES (Copy từ AttendanceServiceImpl) ---
    @Autowired
    private UsersRepository usersRepository;
    @Autowired
    private FaceVectorRepository faceVectorRepository;

    // --- HẰNG SỐ (Copy từ AttendanceServiceImpl) ---
    private static final double MIN_SIMILARITY_THRESHOLD = 0.62;
    private static final int EMBEDDING_SIZE = 128;
    private static final double MASK_SIMILARITY_THRESHOLD = 0.40;



    // Giải mã mảng byte thành vector float 128 chiều (embedding khuôn mặt)
    private float[] decodeVector(byte[] vectorBytes) {
        if (vectorBytes == null || vectorBytes.length != EMBEDDING_SIZE * 4) {
            logger.warn("Vector size mismatch. Expected {} bytes, got {}",
                    EMBEDDING_SIZE * 4, vectorBytes == null ? 0 : vectorBytes.length);
            return null;
        }

        float[] vector = new float[EMBEDDING_SIZE];
        ByteBuffer buffer = ByteBuffer.wrap(vectorBytes).order(ByteOrder.nativeOrder());

        for (int i = 0; i < EMBEDDING_SIZE; i++) {
            vector[i] = buffer.getFloat();
        }
        return vector;
    }

    // Tính toán độ tương đồng cosine giữa hai vector khuôn mặt
    private double calculateCosineSimilarity(float[] vectorA, float[] vectorB) {
        if (vectorA == null || vectorB == null || vectorA.length != vectorB.length) {
            return 0.0;
        }

        double dotProduct = 0.0;
        double normA = 0.0;
        double normB = 0.0;

        for (int i = 0; i < vectorA.length; i++) {
            dotProduct += vectorA[i] * vectorB[i];
            normA += vectorA[i] * vectorA[i];
            normB += vectorB[i] * vectorB[i];
        }

        if (normA == 0.0 || normB == 0.0) {
            return 0.0;
        }

        return dotProduct / (Math.sqrt(normA) * Math.sqrt(normB));
    }




    // Đăng ký vector khuôn mặt mới cho nhân viên (không đeo khẩu trang)
    @Override
    @Transactional
    public void registerFaceVector(String employeeCode, String faceVectorBase64) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                        "Employee not found: " + employeeCode));

        List<FaceVector> existingVectors = faceVectorRepository.findAllByUsers(user);
        if (!existingVectors.isEmpty()) {
            faceVectorRepository.deleteAll(existingVectors);
            logger.info("Deleted {} old face vector(s) for user: {}",
                    existingVectors.size(), employeeCode);
        }

        byte[] faceVectorBytes;
        try {
            faceVectorBytes = Base64.getDecoder().decode(faceVectorBase64);
        } catch (IllegalArgumentException e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid Base64 face vector");
        }

        if (faceVectorBytes.length != EMBEDDING_SIZE * 4) {
            logger.error("Vector size error - Expected {} bytes, got {}",
                    EMBEDDING_SIZE * 4, faceVectorBytes.length);
            throw new BusinessException(ErrorCode.INVALID_INPUT,
                    String.format("Invalid vector size. Expected %d bytes, got %d bytes",
                            EMBEDDING_SIZE * 4, faceVectorBytes.length));
        }

        FaceVector newVector = new FaceVector();
        newVector.setUsers(user);
        newVector.setFacevector(faceVectorBytes);
        newVector.setCreated_at(LocalDateTime.now());

        faceVectorRepository.save(newVector);

        logger.info(" Face vector registered successfully for user: {}", employeeCode);
    }

    // Đăng ký vector khuôn mặt mới cho nhân viên (có hỗ trợ khẩu trang)
    @Override
    @Transactional
    public void registerFaceVectorWithMask(String employeeCode, String faceVectorBase64, String upperFaceVector) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(
                        ErrorCode.USER_NOT_EXISTED,
                        "Employee not found: " + employeeCode));

        byte[] vectorBytes;
        try {
            vectorBytes = Base64.getDecoder().decode(faceVectorBase64);
        } catch (Exception e) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid Base64 face vector");
        }

        if (vectorBytes.length != EMBEDDING_SIZE * 4) {
            throw new BusinessException(ErrorCode.INVALID_INPUT,
                    String.format("Invalid vector size. Expected %d bytes, got %d bytes",
                            EMBEDDING_SIZE * 4, vectorBytes.length));
        }

        byte[] upperVectorBytes = null;
        boolean hasMaskSupport = false;

        if (upperFaceVector != null && !upperFaceVector.trim().isEmpty()) {
            try {
                upperVectorBytes = Base64.getDecoder().decode(upperFaceVector);
                if (upperVectorBytes.length == EMBEDDING_SIZE * 4) {
                    hasMaskSupport = true;
                    logger.info("Upper face vector validated: {} bytes", upperVectorBytes.length);
                } else {
                    logger.warn("Upper face vector has invalid size: {}, ignoring", upperVectorBytes.length);
                    upperVectorBytes = null;
                }
            } catch (Exception e) {
                logger.warn("Failed to decode upper face vector: {}", e.getMessage());
            }
        }

        List<FaceVector> existingVectors = faceVectorRepository.findAllByUsers(user);
        if (!existingVectors.isEmpty()) {
            faceVectorRepository.deleteAll(existingVectors);
            logger.info("Deleted {} old face vector(s) for user: {}",
                    existingVectors.size(), employeeCode);
        }

        FaceVector faceVector = new FaceVector();
        faceVector.setUsers(user);
        faceVector.setFacevector(vectorBytes);
        faceVector.setUpperFaceVector(upperVectorBytes);
        faceVector.setHasMaskSupport(hasMaskSupport);
        faceVector.setCreated_at(LocalDateTime.now());

        faceVectorRepository.save(faceVector);

        logger.info(" Face vector registered for employee: {} (mask support: {})",
                employeeCode, hasMaskSupport);
    }

    // Xóa toàn bộ vector khuôn mặt của nhân viên theo mã nhân viên
    @Override
    @Transactional
    public void deleteFaceVectorByEmployeeCode(String employeeCode) {
        Users user = usersRepository.findByLoginId(employeeCode)
                .orElseThrow(() -> new BusinessException(ErrorCode.USER_NOT_EXISTED,
                        "Employee not found: " + employeeCode));
        List<FaceVector> vectors = faceVectorRepository.findAllByUsers(user);
        if (vectors.isEmpty()) {
            logger.warn("No face vectors to delete for user: {}", employeeCode);
            return;
        }
        faceVectorRepository.deleteAll(vectors);
        logger.info("Deleted {} face vector(s) for user: {}", vectors.size(), employeeCode);
    }

    // Xác thực vector khuôn mặt mới với các vector đã lưu của nhân viên (so sánh cosine similarity)
    @Override
    public boolean verifyFaceVector(Users user, byte[] newFaceVectorBytes) {
        float[] newVector = decodeVector(newFaceVectorBytes);
        if (newVector == null) {
            logger.warn("Invalid face vector from client");
            return false;
        }

        List<FaceVector> storedVectors = faceVectorRepository.findAllByUsers(user);
        if (storedVectors.isEmpty()) {
            logger.warn("No face vectors registered for user: {}", user.getEmployeeCode());
            return false;
        }

        double maxSimilarity = 0.0;
        String matchType = "none";

        for (FaceVector storedVector : storedVectors) {
            // Try full face match first
            float[] storedFullFace = decodeVector(storedVector.getFacevector());
            if (storedFullFace != null) {
                double fullFaceSimilarity = calculateCosineSimilarity(newVector, storedFullFace);
                if (fullFaceSimilarity > maxSimilarity) {
                    maxSimilarity = fullFaceSimilarity;
                    matchType = "full face";
                }
            }

            // Try upper face (mask) if available
            if (Boolean.TRUE.equals(storedVector.getHasMaskSupport()) && storedVector.getUpperFaceVector() != null) {
                float[] storedUpperFace = decodeVector(storedVector.getUpperFaceVector());
                if (storedUpperFace != null) {
                    double upperFaceSimilarity = calculateCosineSimilarity(newVector, storedUpperFace);

                    //  BOOST UPPER FACE (vì chính xác hơn khi đeo mask)
                    double adjustedUpperSimilarity = upperFaceSimilarity * 1.20;

                    if (adjustedUpperSimilarity > maxSimilarity) {
                        maxSimilarity = adjustedUpperSimilarity;
                        matchType = "upper face (mask)";
                    }
                }
            }
        }

        // Use lower threshold for mask recognition
        double threshold = matchType.contains("mask") ? MASK_SIMILARITY_THRESHOLD : MIN_SIMILARITY_THRESHOLD;

        logger.info("Face verification for {}: similarity = {:.4f} (type: {}, threshold: {:.4f})",
                user.getEmployeeCode(), maxSimilarity, matchType, threshold);

        return maxSimilarity >= threshold;
    }

    // Tìm kiếm nhân viên dựa trên vector khuôn mặt đầu vào (so sánh với toàn bộ vector trong hệ thống)
    @Override
    public Users findUserByFaceVector(byte[] inputFaceVectorBytes) {
        //  PERFORMANCE: Sử dụng eager loading để tránh N+1 query

        float[] inputVector = decodeVector(inputFaceVectorBytes);
        if (inputVector == null) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "Invalid face vector");
        }

        //  OPTIMIZED: Dùng findAllEagerWithUsers() thay vì findAllWithUser()
        List<FaceVector> allVectors = faceVectorRepository.findAllEagerWithUsers();
        if (allVectors.isEmpty()) {
            throw new BusinessException(ErrorCode.INVALID_INPUT, "No registered faces in system");
        }

        double maxSimilarity = 0.0;
        Users matchedUser = null;
        String matchType = "none";

        for (FaceVector storedVector : allVectors) {
            // Try full face
            float[] storedFullFace = decodeVector(storedVector.getFacevector());
            if (storedFullFace != null) {
                double fullFaceSimilarity = calculateCosineSimilarity(inputVector, storedFullFace);

                logger.debug("Similarity check - Employee: {} | Full face: {:.4f}",
                        storedVector.getUsers().getEmployeeCode(), fullFaceSimilarity);

                if (fullFaceSimilarity > maxSimilarity) {
                    maxSimilarity = fullFaceSimilarity;
                    matchedUser = storedVector.getUsers();
                    matchType = "full face";
                }
            }

            // Try upper face (mask)
            if (Boolean.TRUE.equals(storedVector.getHasMaskSupport()) && storedVector.getUpperFaceVector() != null) {
                float[] storedUpperFace = decodeVector(storedVector.getUpperFaceVector());
                if (storedUpperFace != null) {
                    double upperFaceSimilarity = calculateCosineSimilarity(inputVector, storedUpperFace);

                    logger.debug("Similarity check - Employee: {} | Upper face (mask): {:.4f}",
                            storedVector.getUsers().getEmployeeCode(), upperFaceSimilarity);

                    if (upperFaceSimilarity > maxSimilarity) {
                        maxSimilarity = upperFaceSimilarity;
                        matchedUser = storedVector.getUsers();
                        matchType = "upper face (mask)";
                    }
                }
            }
        }

        // Use appropriate threshold
        double threshold = matchType.contains("mask") ? MASK_SIMILARITY_THRESHOLD : MIN_SIMILARITY_THRESHOLD;
        double confidencePercent = maxSimilarity * 100;

        logger.info("Auto-detect result - Max Similarity: {:.2f}% (Type: {}, Threshold: {:.2f}%)",
                confidencePercent, matchType, threshold * 100);

        if (maxSimilarity >= threshold && matchedUser != null) {
            logger.info(" Face matched: {} (Confidence: {}%, Type: {})",
                    matchedUser.getEmployeeCode(), (int) confidencePercent, matchType);
            return matchedUser;
        } else {
            throw new BusinessException(ErrorCode.INVALID_INPUT,
                    String.format("Employee not found. Similarity: %.2f%% (Threshold: %.2f%%)",
                            confidencePercent, threshold * 100));
        }
    }
}