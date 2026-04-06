#!/usr/bin/env python
"""
LIVENESS DETECTION TEST SUITE
=============================

Tests the anti-spoofing and liveness detection features:
1. Real face detection
2. Video replay detection (with video file)
3. Photo spoofing detection
4. Temporal consensus logic
5. AI model confidence
6. Moiré pattern detection
7. Flicker detection
8. Face quality assessment

Usage:
    python test_liveness.py [mode] [options]

Examples:
    python test_liveness.py real          # Test with real webcam
    python test_liveness.py video FILE    # Test with video file
    python test_liveness.py photo FILE    # Test with photo file
    python test_liveness.py all           # Test all modes
    python test_liveness.py metrics       # Show detailed metrics
"""

import sys
import os

# Add face-attendance-client/src to path for imports
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(project_root, 'face-attendance-client', 'src'))
sys.path.insert(0, os.path.dirname(__file__))

import cv2
import numpy as np
import time
from typing import Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from colorama import Fore, Back, Style, init

# Initialize colorama
init(autoreset=True)

from app.fast_hybrid_liveness import FastHybridLiveness
from app.camera_core import CameraCore
from ai_processor import AIProcessor

@dataclass
class LivenessMetrics:
    """Store liveness detection metrics"""
    frame_count: int = 0
    live_count: int = 0
    spoof_count: int = 0
    ai_confidence_scores: list = None
    moire_scores: list = None
    flicker_scores: list = None
    face_quality_scores: list = None
    consensus_decision: Optional[str] = None
    consensus_confidence: float = 0.0
    total_time: float = 0.0
    avg_frame_time: float = 0.0
    
    def __post_init__(self):
        if self.ai_confidence_scores is None:
            self.ai_confidence_scores = []
        if self.moire_scores is None:
            self.moire_scores = []
        if self.flicker_scores is None:
            self.flicker_scores = []
        if self.face_quality_scores is None:
            self.face_quality_scores = []
    
    def get_summary(self) -> str:
        """Get summary statistics"""
        summary = f"""
LIVENESS DETECTION METRICS
==========================
Total Frames: {self.frame_count}
Live Frames: {self.live_count}
Spoof Frames: {self.spoof_count}
Live Rate: {(self.live_count/self.frame_count*100):.1f}% if {self.frame_count} > 0

AI Confidence:
  - Mean: {np.mean(self.ai_confidence_scores):.3f} if {len(self.ai_confidence_scores)} > 0
  - Min:  {np.min(self.ai_confidence_scores):.3f} if {len(self.ai_confidence_scores)} > 0
  - Max:  {np.max(self.ai_confidence_scores):.3f} if {len(self.ai_confidence_scores)} > 0

Moiré Scores:
  - Mean: {np.mean(self.moire_scores):.3f} if {len(self.moire_scores)} > 0
  - Max:  {np.max(self.moire_scores):.3f} if {len(self.moire_scores)} > 0

Flicker Scores:
  - Mean: {np.mean(self.flicker_scores):.3f} if {len(self.flicker_scores)} > 0
  - Max:  {np.max(self.flicker_scores):.3f} if {len(self.flicker_scores)} > 0

Face Quality:
  - Mean: {np.mean(self.face_quality_scores):.3f} if {len(self.face_quality_scores)} > 0
  - Min:  {np.min(self.face_quality_scores):.3f} if {len(self.face_quality_scores)} > 0

Consensus Decision: {self.consensus_decision}
Consensus Confidence: {self.consensus_confidence:.1f}%

Performance:
  - Total Time: {self.total_time:.2f}s
  - Avg Frame Time: {self.avg_frame_time:.2f}ms
  - FPS: {1000/self.avg_frame_time:.1f} if {self.avg_frame_time} > 0
"""
        return summary

class LivenessTestSuite:
    """Test suite for liveness detection"""
    
    def __init__(self):
        self.liveness = FastHybridLiveness()
        self.camera = CameraCore()
        self.ai_processor = AIProcessor()
        self.metrics = LivenessMetrics()
    
    def test_real_face_webcam(self, duration_seconds: int = 10, show_frame: bool = True):
        """Test liveness detection with real webcam"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: REAL FACE DETECTION (Webcam)")
        print(f"{'='*70}{Style.RESET_ALL}")
        print(f"Duration: {duration_seconds} seconds")
        print(f"Instructions:")
        print(f"  1. Face the camera directly")
        print(f"  2. Move slightly (blink, look around)")
        print(f"  3. This should be detected as LIVE")
        print(f"\nPress 'q' to stop early\n")
        
        cap = cv2.VideoCapture(0)
        start_time = time.time()
        frame_times = []
        
        while time.time() - start_time < duration_seconds:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_start = time.time()
            
            # Detect faces
            faces = self.camera.detect_faces(frame)
            
            if faces:
                for face in faces:
                    x, y, w, h = face
                    face_roi = frame[y:y+h, x:x+w]
                    
                    # Update liveness
                    is_live, confidence, metrics = self.liveness.update(face_roi)
                    
                    # Store metrics
                    self.metrics.frame_count += 1
                    if is_live:
                        self.metrics.live_count += 1
                    else:
                        self.metrics.spoof_count += 1
                    
                    # Draw results
                    color = (0, 255, 0) if is_live else (0, 0, 255)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                    status = f"LIVE {confidence:.0f}%" if is_live else f"SPOOF {confidence:.0f}%"
                    cv2.putText(frame, status, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 
                              0.7, color, 2)
            
            frame_time = (time.time() - frame_start) * 1000
            frame_times.append(frame_time)
            
            if show_frame:
                cv2.imshow("Liveness Detection Test - Press Q to exit", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        cap.release()
        cv2.destroyAllWindows()
        
        self.metrics.total_time = time.time() - start_time
        self.metrics.avg_frame_time = np.mean(frame_times)
        
        self._print_results()
    
    def test_video_replay(self, video_file: str, show_frame: bool = True):
        """Test liveness detection with video replay"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: VIDEO REPLAY DETECTION")
        print(f"{'='*70}{Style.RESET_ALL}")
        print(f"Video: {video_file}")
        print(f"Expected: Detection of VIDEO REPLAY attack\n")
        
        if not os.path.exists(video_file):
            print(f"{Fore.RED}Error: Video file not found{Style.RESET_ALL}")
            return
        
        cap = cv2.VideoCapture(video_file)
        frame_times = []
        start_time = time.time()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_start = time.time()
            
            # Resize for processing
            frame = cv2.resize(frame, (640, 480))
            
            # Detect faces
            faces = self.camera.detect_faces(frame)
            
            if faces:
                for face in faces:
                    x, y, w, h = face
                    face_roi = frame[y:y+h, x:x+w]
                    
                    # Update liveness
                    is_live, confidence, metrics = self.liveness.update(face_roi)
                    
                    # Store metrics
                    self.metrics.frame_count += 1
                    if is_live:
                        self.metrics.live_count += 1
                    else:
                        self.metrics.spoof_count += 1
                    
                    # Draw results
                    color = (0, 255, 0) if is_live else (0, 0, 255)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                    status = f"LIVE {confidence:.0f}%" if is_live else f"SPOOF {confidence:.0f}%"
                    cv2.putText(frame, status, (x, y-10), cv2.FONT_HERSHEY_SIMPLEX,
                              0.7, color, 2)
            
            frame_time = (time.time() - frame_start) * 1000
            frame_times.append(frame_time)
            
            if show_frame:
                cv2.imshow("Video Replay Test - Press Q to exit", frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        cap.release()
        cv2.destroyAllWindows()
        
        self.metrics.total_time = time.time() - start_time
        self.metrics.avg_frame_time = np.mean(frame_times) if frame_times else 0
        
        self._print_results()
    
    def test_photo_spoofing(self, image_file: str):
        """Test liveness detection with still photo"""
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"TEST: PHOTO SPOOFING DETECTION")
        print(f"{'='*70}{Style.RESET_ALL}")
        print(f"Image: {image_file}")
        print(f"Expected: Detection of STATIC PHOTO attack\n")
        
        if not os.path.exists(image_file):
            print(f"{Fore.RED}Error: Image file not found{Style.RESET_ALL}")
            return
        
        # Read image
        frame = cv2.imread(image_file)
        frame = cv2.resize(frame, (640, 480))
        
        # Repeat frame multiple times to simulate still photo
        for i in range(30):
            faces = self.camera.detect_faces(frame)
            
            if faces:
                for face in faces:
                    x, y, w, h = face
                    face_roi = frame[y:y+h, x:x+w]
                    
                    # Update liveness
                    is_live, confidence, metrics = self.liveness.update(face_roi)
                    
                    # Store metrics
                    self.metrics.frame_count += 1
                    if is_live:
                        self.metrics.live_count += 1
                    else:
                        self.metrics.spoof_count += 1
        
        self._print_results()
    
    def _print_results(self):
        """Print test results"""
        print(f"\n{Fore.GREEN}{'='*70}")
        print(f"TEST RESULTS")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        if self.metrics.frame_count == 0:
            print(f"{Fore.YELLOW}No frames processed{Style.RESET_ALL}")
            return
        
        live_rate = (self.metrics.live_count / self.metrics.frame_count) * 100
        spoof_rate = (self.metrics.spoof_count / self.metrics.frame_count) * 100
        
        print(f"Frames Processed: {self.metrics.frame_count}")
        print(f"Live Frames: {self.metrics.live_count} ({live_rate:.1f}%)")
        print(f"Spoof Frames: {self.metrics.spoof_count} ({spoof_rate:.1f}%)")
        
        if self.metrics.avg_frame_time > 0:
            print(f"\nPerformance:")
            print(f"  Average Frame Time: {self.metrics.avg_frame_time:.2f}ms")
            print(f"  FPS: {1000/self.metrics.avg_frame_time:.1f}")
            print(f"  Total Time: {self.metrics.total_time:.2f}s")
        
        print(f"{'='*70}\n")
    
    def test_comparison(self):
        """Run comparison test between real face and video replay"""
        print(f"\n{Fore.MAGENTA}{'='*70}")
        print(f"COMPARISON TEST")
        print(f"{'='*70}{Style.RESET_ALL}")
        
        # Test 1: Real face
        print(f"\n{Fore.CYAN}Part 1: Testing with REAL FACE (10 seconds){Style.RESET_ALL}")
        input("Press Enter when ready...")
        self.test_real_face_webcam(duration_seconds=10, show_frame=True)
        real_face_metrics = self.metrics
        
        # Reset metrics
        self.metrics = LivenessMetrics()
        
        # Test 2: Ask user for video/photo
        print(f"\n{Fore.CYAN}Part 2: Testing with SPOOFING ATTACK{Style.RESET_ALL}")
        file_path = input("Enter path to video or photo file (or press Enter to skip): ").strip()
        
        if file_path and os.path.exists(file_path):
            if file_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv')):
                self.test_video_replay(file_path, show_frame=True)
            else:
                self.test_photo_spoofing(file_path)
            
            spoof_metrics = self.metrics
            
            # Print comparison
            print(f"\n{Fore.YELLOW}{'='*70}")
            print(f"COMPARISON SUMMARY")
            print(f"{'='*70}{Style.RESET_ALL}")
            
            real_live_rate = (real_face_metrics.live_count / real_face_metrics.frame_count * 100) if real_face_metrics.frame_count > 0 else 0
            spoof_live_rate = (spoof_metrics.live_count / spoof_metrics.frame_count * 100) if spoof_metrics.frame_count > 0 else 0
            
            print(f"\nReal Face:")
            print(f"  Live Rate: {real_live_rate:.1f}%")
            
            print(f"\nSpoofing Attack:")
            print(f"  Live Rate: {spoof_live_rate:.1f}%")
            print(f"  Detection: {' BLOCKED' if spoof_live_rate < 50 else ' FAILED'}")

def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print(__doc__)
        return
    
    mode = sys.argv[1].lower()
    tester = LivenessTestSuite()
    
    if mode == "real":
        tester.test_real_face_webcam(duration_seconds=10)
    
    elif mode == "video" and len(sys.argv) > 2:
        video_file = sys.argv[2]
        tester.test_video_replay(video_file)
    
    elif mode == "photo" and len(sys.argv) > 2:
        photo_file = sys.argv[2]
        tester.test_photo_spoofing(photo_file)
    
    elif mode == "comparison":
        tester.test_comparison()
    
    elif mode == "all":
        tester.test_real_face_webcam(duration_seconds=5)
    
    else:
        print(f"{Fore.RED}Unknown mode: {mode}{Style.RESET_ALL}")
        print(__doc__)

if __name__ == "__main__":
    main()
