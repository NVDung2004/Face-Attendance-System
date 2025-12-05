package org.example.faceattendancesystem.service.impl;

import jakarta.transaction.Transactional;
import lombok.RequiredArgsConstructor;
import org.example.faceattendancesystem.dto.PayrollAdjustmentRequest;
import org.example.faceattendancesystem.dto.PayrollResponseDTO;
import org.example.faceattendancesystem.entity.*;
import org.example.faceattendancesystem.enums.OtRequestStatus;
import org.example.faceattendancesystem.repository.*;
import org.example.faceattendancesystem.service.PayrollService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.stereotype.Service;
import org.example.faceattendancesystem.enums.Status;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.time.LocalDate;
import java.util.List;

@Service
@RequiredArgsConstructor
public class PayrollServiceImpl implements PayrollService {

    private final UsersRepository usersRepository;
    private final AttendanceLogRepository attendanceLogRepository;
    private final OtRequestsRepository otRequestsRepository;
    private final JobLevelRepository jobLevelRepository;

    private static final BigDecimal OT_150 = BigDecimal.valueOf(1.5);
    private static final BigDecimal OT_200 = BigDecimal.valueOf(2.0);
    private static final BigDecimal OT_300 = BigDecimal.valueOf(3.0);
    private static final BigDecimal INSURANCE_RATE = BigDecimal.valueOf(0.105); // 10.5%
    private static final BigDecimal PERSONAL_ALLOWANCE = BigDecimal.valueOf(11_000_000); // giảm trừ gia cảnh
   @Autowired
   private PayrollAdjustmentRepository payrollAdjustmentRepository;
    @Override
    public PayrollResponseDTO calculatePayroll(String employeeCode, int month, int year) {
        Users user = usersRepository.findByEmployeeCode(employeeCode)
                .orElseThrow(() -> new RuntimeException("Không tìm thấy nhân viên: " + employeeCode));

        JobLevel jobLevel = user.getJobLevel();
        if (jobLevel == null) {
            throw new RuntimeException("Nhân viên chưa được set cấp bậc");
        }

        BigDecimal hourlyRate = jobLevel.getHourlyRate();
        BigDecimal negotiatedSalary = user.getNegotiatedSalary() != null && user.getNegotiatedSalary().compareTo(BigDecimal.ZERO) > 0
                ? user.getNegotiatedSalary()
                : jobLevel.getBaseSalary();

        LocalDate startOfMonth = LocalDate.of(year, month, 1);
        LocalDate endOfMonth = startOfMonth.withDayOfMonth(startOfMonth.lengthOfMonth());

        // 1. Lấy chấm công + OT đã duyệt
        List<AttendanceLog> logs = attendanceLogRepository
                .findByUserAndCheckInTimeBetween(user, startOfMonth.atStartOfDay(), endOfMonth.plusDays(1).atStartOfDay());

        List<OtRequests> approvedOt = otRequestsRepository
                .findByUserAndStatusAndRequestDateBetween(user, OtRequestStatus.APPROVED, startOfMonth.atStartOfDay(), endOfMonth.plusDays(1).atStartOfDay());


        // 2. Tính số ngày công
        long workingDays = logs.stream()
                .map(log -> log.getCheckInTime().toLocalDate())
                .distinct()
                .count();

        //  // 3. Tính tiền OT – ĐÃ SỬA ĐÚNG THEO ENUM OtType CỦA BẠN
        BigDecimal otAmount = approvedOt.stream()
                .map(ot -> {
                    BigDecimal multiplier = switch (ot.getType()) {   // ← ĐÚNG ENUM CỦA BẠN
                        case HOLIDAY -> OT_300;
                        case WEEKEND -> OT_200;
                        case NORMAL  -> OT_150;
                        default      -> OT_150; // fallback an toàn
                    };
                    // Dùng getRequestHours() như bạn đã đổi tên
                    return hourlyRate
                            .multiply(BigDecimal.valueOf(ot.getRequestHours()))
                            .multiply(multiplier);
                })
                .reduce(BigDecimal.ZERO, BigDecimal::add)
                .setScale(0, RoundingMode.HALF_UP);

        int totalOtHours = approvedOt.stream()
                .mapToInt(ot -> ot.getRequestHours().intValue())
                .sum();


        // 4. Tính lương gross
        BigDecimal grossSalary = negotiatedSalary.add(otAmount);

        // 5. BHXH, BHYT, BHTN
        BigDecimal insurance = grossSalary.multiply(INSURANCE_RATE).setScale(0, RoundingMode.HALF_UP);

        // 6. Thuế TNCN (đơn giản hóa – chỉ tính bậc 1-2 cho dễ demo)
        BigDecimal taxable = grossSalary.subtract(insurance).subtract(PERSONAL_ALLOWANCE);
        if (taxable.compareTo(BigDecimal.ZERO) < 0) taxable = BigDecimal.ZERO;

        BigDecimal tax = BigDecimal.ZERO;
        if (taxable.compareTo(BigDecimal.valueOf(5_000_000)) > 0) {
            tax = taxable.multiply(BigDecimal.valueOf(0.1)).subtract(BigDecimal.valueOf(250_000));
        } else {
            tax = taxable.multiply(BigDecimal.valueOf(0.05));
        }
        tax = tax.setScale(0, RoundingMode.HALF_UP);

        // 7. Lương ròng
        BigDecimal netSalary = grossSalary.subtract(insurance).subtract(tax);

        // 8. Build response
        PayrollResponseDTO dto = new PayrollResponseDTO();
        dto.setEmployeeCode(user.getEmployeeCode());
        dto.setFullName(user.getFullName());
        dto.setLevelName(jobLevel.getLevelName());
        dto.setBaseSalary(jobLevel.getBaseSalary());
        dto.setNegotiatedSalary(negotiatedSalary);
        dto.setWorkingDays((int) workingDays);
        dto.setTotalOtHours(totalOtHours);
        dto.setOtAmount(otAmount);
        dto.setGrossSalary(grossSalary);
        dto.setInsurance(insurance);
        dto.setTaxableIncome(taxable);
        dto.setPersonalIncomeTax(tax);
        dto.setNetSalary(netSalary);
        dto.setMonthYear(month + "/" + year);

        return dto;
    }
    @Override
    public List<PayrollResponseDTO> calculatePayrollForAll(int month, int year, int page, int size) {
        Pageable pageable = PageRequest.of(page, size);
        Page<Users> userPage = usersRepository.findAllByStatus(Status.ACTIVATED, pageable);

        return userPage.getContent().stream()
                .map(user -> {
                    try {
                        return calculatePayroll(user.getEmployeeCode(), month, year);
                    } catch (Exception e) {
                        // Nếu nhân viên nào lỗi → vẫn trả về thông tin cơ bản
                        PayrollResponseDTO errorDto = new PayrollResponseDTO();
                        errorDto.setEmployeeCode(user.getEmployeeCode());
                        errorDto.setFullName(user.getFullName());
                        errorDto.setLevelName("N/A");
                        errorDto.setNetSalary(BigDecimal.ZERO);
                        errorDto.setMonthYear(month + "/" + year);
                        return errorDto;
                    }
                })
                .toList();
    }

    @Override
    @Transactional
    public PayrollResponseDTO adjustPayroll(PayrollAdjustmentRequest request) {

        // 1. Tính lương gốc trước
        PayrollResponseDTO payroll = calculatePayroll(
                request.getEmployeeCode(),
                request.getMonth(),
                request.getYear()
        );

        // 2. Cộng/trừ điều chỉnh vào grossSalary
        BigDecimal adjustment = request.getAdjustmentAmount();
        BigDecimal newGrossSalary = payroll.getGrossSalary().add(adjustment);

        // 3. TÍNH LẠI BẢO HIỂM + THUẾ (vì gross thay đổi)
        BigDecimal newInsurance = newGrossSalary.multiply(INSURANCE_RATE).setScale(0, RoundingMode.HALF_UP);

        BigDecimal taxable = newGrossSalary
                .subtract(newInsurance)
                .subtract(PERSONAL_ALLOWANCE)
                .max(BigDecimal.ZERO);

        BigDecimal newTax = calculateIncomeTax(taxable); // dùng hàm chuẩn 7 bậc

        BigDecimal newNetSalary = newGrossSalary.subtract(newInsurance).subtract(newTax);

        // 4. Cập nhật DTO
        payroll.setGrossSalary(newGrossSalary);
        payroll.setInsurance(newInsurance);
        payroll.setTaxableIncome(taxable);
        payroll.setPersonalIncomeTax(newTax);
        payroll.setNetSalary(newNetSalary);
        payroll.setAdjustmentAmount(adjustment); // thêm field này vào DTO
        payroll.setAdjustmentReason(request.getReason());

        // 5. Lưu lịch sử điều chỉnh
        PayrollAdjustment adj = new PayrollAdjustment();
        adj.setEmployeeCode(request.getEmployeeCode());
        adj.setMonth(request.getMonth());
        adj.setYear(request.getYear());
        adj.setAdjustmentAmount(adjustment);
        adj.setReason(request.getReason());
        payrollAdjustmentRepository.save(adj);

        return payroll;
    }
    private BigDecimal calculateIncomeTax(BigDecimal income) {
        if (income.compareTo(BigDecimal.valueOf(5_000_000)) <= 0)
            return income.multiply(BigDecimal.valueOf(0.05));

        if (income.compareTo(BigDecimal.valueOf(10_000_000)) <= 0)
            return income.multiply(BigDecimal.valueOf(0.10)).subtract(BigDecimal.valueOf(250_000));

        if (income.compareTo(BigDecimal.valueOf(18_000_000)) <= 0)
            return income.multiply(BigDecimal.valueOf(0.15)).subtract(BigDecimal.valueOf(750_000));

        if (income.compareTo(BigDecimal.valueOf(32_000_000)) <= 0)
            return income.multiply(BigDecimal.valueOf(0.20)).subtract(BigDecimal.valueOf(1_650_000));

        if (income.compareTo(BigDecimal.valueOf(52_000_000)) <= 0)
            return income.multiply(BigDecimal.valueOf(0.25)).subtract(BigDecimal.valueOf(3_250_000));

        if (income.compareTo(BigDecimal.valueOf(80_000_000)) <= 0)
            return income.multiply(BigDecimal.valueOf(0.30)).subtract(BigDecimal.valueOf(5_850_000));

        return income.multiply(BigDecimal.valueOf(0.35)).subtract(BigDecimal.valueOf(9_850_000));
    }
}