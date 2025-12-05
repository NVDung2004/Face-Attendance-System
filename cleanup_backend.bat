@echo off
echo ============================================
echo   BACKEND CLEANUP - MOVE TO removed/
echo ============================================
echo.

REM Tạo thư mục removed nếu chưa có
if not exist "removed" mkdir "removed"
if not exist "removed\entity" mkdir "removed\entity"
if not exist "removed\enums" mkdir "removed\enums"
if not exist "removed\repository" mkdir "removed\repository"
if not exist "removed\service" mkdir "removed\service"
if not exist "removed\service\impl" mkdir "removed\service\impl"
if not exist "removed\controller" mkdir "removed\controller"

echo.
echo [1/6] Moving Leave Management files...
move "src\main\java\org\example\faceattendancesystem\entity\LeaveRequest.java" "removed\entity\" 2>nul
move "src\main\java\org\example\faceattendancesystem\enums\LeaveType.java" "removed\enums\" 2>nul
move "src\main\java\org\example\faceattendancesystem\repository\LeaveRequestRepository.java" "removed\repository\" 2>nul
move "src\main\java\org\example\faceattendancesystem\service\LeaveRequestService.java" "removed\service\" 2>nul
move "src\main\java\org\example\faceattendancesystem\service\impl\LeaveRequestServiceImpl.java" "removed\service\impl\" 2>nul
move "src\main\java\org\example\faceattendancesystem\controller\LeaveRequestController.java" "removed\controller\" 2>nul
echo    Done! (6 files)

echo.
echo [2/6] Moving OT Request files...
move "src\main\java\org\example\faceattendancesystem\entity\OtRequests.java" "removed\entity\" 2>nul
move "src\main\java\org\example\faceattendancesystem\enums\OtRequestStatus.java" "removed\enums\" 2>nul
move "src\main\java\org\example\faceattendancesystem\enums\OtType.java" "removed\enums\" 2>nul
move "src\main\java\org\example\faceattendancesystem\repository\OtRequestsRepository.java" "removed\repository\" 2>nul
move "src\main\java\org\example\faceattendancesystem\service\OtRequestService.java" "removed\service\" 2>nul
move "src\main\java\org\example\faceattendancesystem\service\impl\OtRequestServiceImpl.java" "removed\service\impl\" 2>nul
move "src\main\java\org\example\faceattendancesystem\controller\AdminOtController.java" "removed\controller\" 2>nul
move "src\main\java\org\example\faceattendancesystem\controller\UserOtController.java" "removed\controller\" 2>nul
echo    Done! (8 files)

echo.
echo [3/6] Moving Payroll files...
move "src\main\java\org\example\faceattendancesystem\service\PayrollService.java" "removed\service\" 2>nul
move "src\main\java\org\example\faceattendancesystem\service\impl\PayrollServiceImpl.java" "removed\service\impl\" 2>nul
move "src\main\java\org\example\faceattendancesystem\controller\PayrollController.java" "removed\controller\" 2>nul
echo    Done! (3 files)

echo.
echo [4/6] Moving Department files (OPTIONAL - comment out if you want to keep)...
REM move "src\main\java\org\example\faceattendancesystem\entity\Department.java" "removed\entity\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\entity\Positions.java" "removed\entity\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\entity\JobLevel.java" "removed\entity\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\repository\DepartmentRepository.java" "removed\repository\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\repository\PositionRepository.java" "removed\repository\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\repository\JobLevelRepository.java" "removed\repository\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\controller\DepartmentController.java" "removed\controller\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\controller\PositionController.java" "removed\controller\" 2>nul
echo    Skipped (commented out)

echo.
echo [5/6] Moving Refresh Token files (OPTIONAL)...
REM move "src\main\java\org\example\faceattendancesystem\entity\RefreshTokens.java" "removed\entity\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\repository\RefreshTokensRepository.java" "removed\repository\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\service\RefreshTokenService.java" "removed\service\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\service\impl\RefreshTokenServiceImpl.java" "removed\service\impl\" 2>nul
echo    Skipped (commented out)

echo.
echo [6/6] Moving Attendance Override files (OPTIONAL - RECOMMEND KEEP)...
REM move "src\main\java\org\example\faceattendancesystem\entity\AttendanceOverride.java" "removed\entity\" 2>nul
REM move "src\main\java\org\example\faceattendancesystem\repository\AttendanceOverrideRepository.java" "removed\repository\" 2>nul
echo    Skipped (recommended to keep for audit)

echo.
echo ============================================
echo   CLEANUP COMPLETE!
echo ============================================
echo   Moved 17 files to removed/ folder
echo.
echo   Next steps:
echo   1. Update SecurityConfig.java (manually)
echo   2. Run: mvn clean install
echo   3. Check for compile errors
echo.
pause