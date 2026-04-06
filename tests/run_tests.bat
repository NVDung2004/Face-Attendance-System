@echo off
REM ============================================
REM Face Attendance System - Test Suite Runner
REM (Run from tests/ folder)
REM ============================================

setlocal enabledelayedexpansion

REM Set paths
set SCRIPT_DIR=%~dp0scripts
set DOCS_DIR=%~dp0docs
set ROOT_DIR=%~dp0..

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    exit /b 1
)

REM Print menu
:MENU
cls
echo.
echo ========================================
echo Face Attendance System - Test Suite
echo ========================================
echo.
echo 1. Install Test Dependencies
echo 2. Quick Health Check (5 min)
echo 3. Backend API Tests (10 min)
echo 4. Comprehensive Tests (10 min)
echo 5. Liveness Detection Test
echo 6. All Tests (40 min)
echo 7. View Documentation
echo 8. Exit
echo.
set /p choice="Select option (1-8): "

if "%choice%"=="1" goto INSTALL_DEPS
if "%choice%"=="2" goto QUICK_CHECK
if "%choice%"=="3" goto BACKEND_TESTS
if "%choice%"=="4" goto COMPREHENSIVE_TESTS
if "%choice%"=="5" goto LIVENESS_TESTS
if "%choice%"=="6" goto ALL_TESTS
if "%choice%"=="7" goto VIEW_DOCS
if "%choice%"=="8" goto EXIT
echo Invalid choice. Please try again.
timeout /t 2 >nul
goto MENU

:INSTALL_DEPS
cls
echo Installing test dependencies...
cd /d "%SCRIPT_DIR%"
python install_test_deps.py
echo.
echo Dependencies installed successfully!
pause
goto MENU

:QUICK_CHECK
cls
echo Running quick health check (5 minutes)...
cd /d "%SCRIPT_DIR%"
python test_all.py quick
pause
goto MENU

:BACKEND_TESTS
cls
echo Running Backend API Tests (10 minutes)...
cd /d "%SCRIPT_DIR%"
python test_backend_api.py all
pause
goto MENU

:COMPREHENSIVE_TESTS
cls
echo Running Comprehensive Tests (10 minutes)...
cd /d "%SCRIPT_DIR%"
python test_comprehensive.py all
pause
goto MENU

:LIVENESS_TESTS
cls
echo Liveness Detection Test Modes:
echo 1. Test with Webcam (Real Face)
echo 2. Test with Video File (Replay Attack)
echo 3. Test with Photo File (Static Attack)
echo 4. Comparison Test (Real vs Spoofing)
echo.
set /p liveness_choice="Select mode (1-4): "

if "%liveness_choice%"=="1" (
    cd /d "%SCRIPT_DIR%"
    python test_liveness.py real
) else if "%liveness_choice%"=="2" (
    cd /d "%SCRIPT_DIR%"
    set /p video_file="Enter path to video file: "
    python test_liveness.py video "!video_file!"
) else if "%liveness_choice%"=="3" (
    cd /d "%SCRIPT_DIR%"
    set /p photo_file="Enter path to photo file: "
    python test_liveness.py photo "!photo_file!"
) else if "%liveness_choice%"=="4" (
    cd /d "%SCRIPT_DIR%"
    python test_liveness.py comparison
) else (
    echo Invalid choice
)

pause
goto MENU

:ALL_TESTS
cls
echo Running Complete Test Suite (40 minutes)...
echo.
echo This will run:
echo - Backend API Tests
echo - Comprehensive Tests
echo - Liveness Detection Tests (with webcam access)
echo.
cd /d "%SCRIPT_DIR%"
python test_all.py all
pause
goto MENU

:VIEW_DOCS
cls
echo.
echo Available Documentation:
echo ========================
echo 1. START_TESTING.md - Quick intro
echo 2. QUICK_TEST_GUIDE.md - 5-minute guide
echo 3. TEST_SUITE_README.md - Complete guide
echo 4. TEST_SUITE_INDEX.md - File overview
echo 5. TEST_SCRIPTS_SUMMARY.md - Script reference
echo 6. Back to menu
echo.
set /p doc_choice="Select document (1-6): "

if "%doc_choice%"=="1" start "" "%DOCS_DIR%\START_TESTING.md"
if "%doc_choice%"=="2" start "" "%DOCS_DIR%\QUICK_TEST_GUIDE.md"
if "%doc_choice%"=="3" start "" "%DOCS_DIR%\TEST_SUITE_README.md"
if "%doc_choice%"=="4" start "" "%DOCS_DIR%\TEST_SUITE_INDEX.md"
if "%doc_choice%"=="5" start "" "%DOCS_DIR%\TEST_SCRIPTS_SUMMARY.md"
if "%doc_choice%"=="6" goto MENU

timeout /t 2 >nul
goto VIEW_DOCS

:EXIT
echo Exiting...
endlocal
exit /b 0
