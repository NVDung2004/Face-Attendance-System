# 🧪 Test Suite Directory

Welcome! This directory contains all test scripts and documentation for the Face Attendance System.

## 📁 Folder Structure

```
tests/
├── run_tests.bat          ← Windows menu (double-click to start)
├── README.md              ← This file
│
├── scripts/               ← All Python test scripts
│   ├── test_all.py                          Master test runner
│   ├── test_backend_api.py                  Backend API tests
│   ├── test_comprehensive.py                Feature tests
│   ├── test_liveness.py                     Liveness detection tests
│   ├── install_test_deps.py                 Dependency installer
│   └── generate_test_data_src.py            Test data generator
│
└── docs/                  ← All documentation
    ├── START_TESTING.md                     ⭐ Start here (2 min)
    ├── QUICK_TEST_GUIDE.md                  Quick start (5 min)
    ├── TEST_SUITE_README.md                 Complete guide (10 min)
    ├── TEST_SUITE_INDEX.md                  File overview
    ├── TEST_SCRIPTS_SUMMARY.md              Script reference
    ├── TEST_SUITE_DELIVERY.md               Package summary
    ├── TESTING_COMPLETE.md                  Creation summary
    └── TESTING_SCRIPTS_INDEX.md             File index
```

##  Quick Start

### Option 1: Windows Users (Easiest)
```bash
Double-click: run_tests.bat
```
Select from menu and follow instructions.

### Option 2: Command Line (Any Platform)
```bash
cd scripts
python install_test_deps.py                 # Install dependencies
python test_all.py quick                    # 5-min health check
python test_all.py all                      # 40-min full test
```

### Option 3: Backend Server First
```bash
# Terminal 1: Start backend
cd ..
mvn spring-boot:run

# Terminal 2: Run tests
cd tests/scripts
python test_backend_api.py all
```

## 📚 Documentation Map

**Start with**: `docs/START_TESTING.md` (2 minutes)

Then read in order:
1. `docs/QUICK_TEST_GUIDE.md` - Common scenarios (5 min)
2. `docs/TEST_SUITE_INDEX.md` - File overview (5 min)
3. `docs/TEST_SUITE_README.md` - Detailed guide (10 min)
4. `docs/TEST_SCRIPTS_SUMMARY.md` - Script reference (as needed)

##  Test Types

### Quick Health Check (5 min)
```bash
python scripts/test_all.py quick
```
 Server connectivity only

### Backend API Tests (10 min)
```bash
python scripts/test_backend_api.py all
```
 70+ API endpoints
 Authentication, profile, attendance, admin, overtime

### Feature Tests (10 min)
```bash
python scripts/test_comprehensive.py all
```
 All system features end-to-end
 User workflows, data consistency

### Liveness Detection (15 min)
```bash
python scripts/test_liveness.py real
```
 Real face detection
 Video replay blocking
 Photo spoofing prevention

### Complete Test Suite (40 min)
```bash
python scripts/test_all.py all
```
 All tests combined
 Full validation

##  Test Credentials

```
Admin:     admin / admin123
Employee:  EMP001 / emp123
```

## ⏱️ Time Estimates

| Test | Duration | When |
|------|----------|------|
| Quick Check | 5 min | Daily |
| Backend Tests | 10 min | Daily |
| Feature Tests | 10 min | 3x/week |
| Liveness Tests | 15 min | 2x/week |
| All Tests | 40 min | Weekly |

##  Prerequisites

Before testing:
- [ ] Backend server running (`mvn spring-boot:run`)
- [ ] Dependencies installed (`python install_test_deps.py`)
- [ ] Database accessible
- [ ] Test users created (admin, EMP001-EMP005)
- [ ] Port 8080 available

##  Expected Results

### Backend Tests Success Rate
```
 28-30 / 30 tests passing
 Success rate: 90-100%
 Average response time: <200ms
```

### Feature Tests Success Rate
```
 All features working
 No authentication failures
 Data consistency maintained
```

### Liveness Detection Accuracy
```
 Real face: 90-98% detected
 Video replay: <20% false positive
 Photo spoof: <10% false positive
```

## 🐛 Quick Troubleshooting

| Issue | Solution |
|-------|----------|
| Backend not running | Run `mvn spring-boot:run` |
| Python modules missing | Run `python scripts/install_test_deps.py` |
| Connection error | Check port 8080 is open |
| Permission denied | Run as administrator |
| Webcam not working | Check camera permissions |

For more help: See `docs/TEST_SUITE_README.md#Troubleshooting`

## 📖 Script Quick Reference

| Script | Purpose | Command |
|--------|---------|---------|
| `test_all.py` | Master runner | `python test_all.py [quick\|all]` |
| `test_backend_api.py` | API tests | `python test_backend_api.py all` |
| `test_comprehensive.py` | Feature tests | `python test_comprehensive.py all` |
| `test_liveness.py` | Liveness tests | `python test_liveness.py real` |
| `install_test_deps.py` | Setup | `python install_test_deps.py` |

## 🎓 Learning Path

### Beginner (15 minutes total)
1. Read: `docs/START_TESTING.md` (2 min)
2. Read: `docs/QUICK_TEST_GUIDE.md` (5 min)
3. Run: `run_tests.bat` (5 min)
4. Review: Results

### Intermediate (30 minutes)
1. Read: `docs/START_TESTING.md` (2 min)
2. Read: `docs/TEST_SUITE_INDEX.md` (5 min)
3. Run: `python test_all.py quick` (5 min)
4. Read: `docs/QUICK_TEST_GUIDE.md` (5 min)
5. Run: Full tests (10 min)

### Advanced (60 minutes)
1. Read: `docs/TEST_SUITE_README.md` (10 min)
2. Read: `docs/TEST_SCRIPTS_SUMMARY.md` (5 min)
3. Run: Tests with `--verbose` (10 min)
4. Study: Script source code (20 min)
5. Customize: As needed (15 min)

##  Getting Started Now

### Step 1: Install Dependencies (2 min)
```bash
cd scripts
python install_test_deps.py
```

### Step 2: Start Backend (1 min)
```bash
cd ../..
mvn spring-boot:run
```
Keep this running!

### Step 3: Run Tests (5+ min)
```bash
cd tests/scripts
python test_all.py quick
```

### Step 4: Review Results
Look for  (passed) and  (failed) indicators.

## 📝 Documentation Files

All files are in `docs/` folder:

- **START_TESTING.md** - 2-minute quick start
- **QUICK_TEST_GUIDE.md** - 5-minute scenarios
- **TEST_SUITE_README.md** - Complete documentation
- **TEST_SUITE_INDEX.md** - File structure overview
- **TEST_SCRIPTS_SUMMARY.md** - Script reference
- **TEST_SUITE_DELIVERY.md** - Package summary
- **TESTING_COMPLETE.md** - Creation summary
- **TESTING_SCRIPTS_INDEX.md** - Complete index

## 🎉 You're Ready!

Start testing now:

**Windows**: Double-click `run_tests.bat`
**Command Line**: `cd scripts && python test_all.py quick`

For detailed info: Read `docs/START_TESTING.md`

---

**Status**:  Complete & Ready for Use
**Created**: 2024-01-04
**Version**: 1.0
