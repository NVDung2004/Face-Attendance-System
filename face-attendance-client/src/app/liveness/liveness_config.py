"""
Liveness Detection Configuration
All constants and thresholds for anti-spoofing detection
"""

# ========== LOGGING CONFIG ==========
LOG_LEVELS = {"DEBUG": 10, "INFO": 20, "WARN": 30, "ERROR": 40}
LOG_LEVEL = "INFO"
DEBUG_DISTANCE = True  # Log distance metrics for debugging bypass attacks

# Color codes for terminal output
COLORS = {
    "DEBUG": "\033[36m",      # Cyan
    "INFO": "\033[32m",       # Green
    "WARN": "\033[33m",       # Yellow
    "ERROR": "\033[31m",      # Red
    "SUCCESS": "\033[92m",    # Bright Green
    "RESET": "\033[0m"        # Reset
}


# ========== LAYER DETECTION THRESHOLDS ==========
# Fake detection thresholds
FAKE_THRESHOLD_SCORE = 24  # Điểm fake threshold cho mặt bình thường
FAKE_THRESHOLD_WITH_GLASSES = 30  # Điểm fake threshold khi mặc kính

MIN_CONTRAST_STD = 25.0  # Độ tương phản tối thiểu - mặt thật có contrast cao
CONTRAST_WEIGHT = 6  # Trọng số contrast khi phát hiện fake

MAX_BRIGHT_PIXEL_RATIO = 0.08  # Tỷ lệ pixel sáng tối đa
BRIGHT_THRESHOLD = 245  # Ngưỡng sáng (0-255) - phát hiện phản xạ
REFLECTION_WEIGHT = 8  # Trọng số phản xạ ánh sáng

MAX_EDGE_SHARPNESS = 180.0  # Độ sắc nét cạnh tối đa - video replay mờ
EDGE_WEIGHT = 7  # Trọng số độ sắc nét

MIN_HIGH_FREQ_ENERGY = 0.006  # Năng lượng tần số cao tối thiểu
TEXTURE_WEIGHT = 5  # Trọng số texture/chi tiết

MAX_BLUE_CHANNEL = 140  # Ngưỡng kênh xanh tối đa
COLOR_WEIGHT = 4  # Trọng số màu sắc

MAX_BRIGHTNESS_STABILITY = 1.5  # Độ ổn định độ sáng - mặt thật ổn định
TEMPORAL_WEIGHT = 8  # Trọng số thời gian

# MOIRE detection - phát hiện lưới LCD từ màn hình
MOIRE_WEIGHT = 8  # Trọng số moire (lưới LCD)
MOIRE_WEIGHT_WITH_GLASSES = 3
MOIRE_THRESHOLD = 15.0  # Ngưỡng moire - giá trị > 15 = morie cao
MOIRE_HARD_REJECT_THRESHOLD = 99999.0  # DISABLED - causes false positives on real faces

MAX_FLICKER_VARIANCE = 2.5  # Phương sai flicker - phát hiện màn hình LCD
FLICKER_WEIGHT = 15  # Trọng số flicker (cao nhất - phát hiện video replay tốt)

# MOIRE pattern tracking - DISABLED (false positives)
HIGH_MOIRE_THRESHOLD = 99999.0  # DISABLED
HIGH_MOIRE_COUNT_REJECT = 99999  # DISABLED

FULL_FRAME_SCREEN_WEIGHT = 8  # Trọng số phát hiện màn hình toàn khung hình
FULL_FRAME_UNIFORMITY_WEIGHT = 6  # Trọng số độ đồng nhất khung hình
SCREEN_REFRESH_WEIGHT = 8  # Trọng số tần số làm tươi màn hình

CORNER_STD_THRESHOLD = 8.0  # Độ lệch chuẩn góc - phát hiện làm nền
GRID_VARIANCE_THRESHOLD = 50.0  # Phương sai lưới
SIMILARITY_THRESHOLD = 0.990  # Ngưỡng tương đồng khung hình

MAX_FACE_RATIO = 0.70  # Tỷ lệ khuôn mặt tối đa trong khung hình
FACE_SIZE_WEIGHT = 12  # Trọng số kích thước mặt

# ========== TEMPORAL WINDOW CONFIG ==========
TEMPORAL_WINDOW_SIZE = 30  # ~1 second at 30fps - cửa sổ 1 giây
TEMPORAL_MIN_FRAMES = 10   # Minimum frames before decision

# Consensus thresholds - ngưỡng quyết định chung
# STRICT: Video replay usually shows paused/LCD patterns early
CONSENSUS_PAUSED_THRESHOLD = 2      # 2 paused detections = block
CONSENSUS_LCD_THRESHOLD = 1         # 1 LCD detection = block
CONSENSUS_ZERO_FLICKER_THRESHOLD = 8   # 8 zero-flicker frames = suspicious
CONSENSUS_FAKE_RATIO_THRESHOLD = 0.55  # 55% fake frames = reject
CONSENSUS_REAL_CONF_THRESHOLD = 0.92  # Mean AI conf > 0.92 = accept
CONSENSUS_MOIRE_STD_MIN = 2.0       # Moire should have some variance (real face)

# ========== SECURITY CONFIG ==========
# Hard fake blocking (time-limited, practical for attendance)
HARD_FAKE_BLOCK_DURATION = 15.0  # Block for 15 seconds
SCENE_CHANGE_THRESHOLD = 0.70  # If histogram correlation < 0.70 = different scene

# LOG RATE LIMITING
BLOCKED_LOG_INTERVAL = 2.0  # Only log blocked message every 2 seconds

# FAKE CREDIT ACCUMULATOR
FAKE_CREDIT_DECAY = 0.92  # Faster decay (was 0.95) - real faces recover quicker
FAKE_CREDIT_HARD_LIMIT = 200.0  # Higher limit (was 150) - more tolerant of noise
FAKE_CREDIT_ACCUMULATE_WEIGHT = 0.3  # Weight for accumulation (lower = slower)

# ========== AI MODEL CONFIG ==========
AI_CHECK_FREQUENCY = 2  # Kiểm tra AI mỗi 2 frame
AI_CONFIDENCE_THRESHOLD = 0.90  # Ngưỡng tự tin AI - > 0.90 = tin cậy
AI_GAP_THRESHOLD = 0.15  # Khoảng cách giữa class real/fake
AI_REQUIRED_PASSES = 4  # Số lần AI phải pass liên tiếp
FAKE_HARD_BLOCK_THRESHOLD = 3  # Số lần fake liên tiếp trước khi block
FAKE_BLOCK_DURATION = 3.0  # Thời gian block (giây)

# ========== POSITION & MOTION CONFIG ==========
MAX_POSITION_DRIFT = 5.0  # Độ trôi vị trí tối đa - mặt có thể move 5px between frames
MAX_HISTOGRAM_SIMILARITY = 0.995  # Tương đồng histogram tối đa - cho phép natural fluctuation
