#!/usr/bin/env python3
"""
Quick test to verify session lock persistence fix.
"""
import sys
sys.path.insert(0, r'c:\Users\Admin\Desktop\FAC\Face-Attendance-System-2\face-attendance-client\src\app')

from fast_hybrid_liveness import FastHybridLivenessTracker
import numpy as np
import time

# Create tracker
tracker = FastHybridLivenessTracker()

print("\n=== TEST 1: Session Lock Persistence ===")
print(f"Initial state - session_locked: {tracker.session_locked}")

# Simulate hard fake detection
tracker.session_locked = True
tracker.hard_fake_details = "Test hard fake"
print(f"After hard fake - session_locked: {tracker.session_locked}")

# Now call reset() - this should NOT clear session_locked
tracker.reset()
print(f"After reset() - session_locked: {tracker.session_locked} (should be TRUE)")

if tracker.session_locked:
    print(" PASS: session_locked persisted across reset()")
else:
    print(" FAIL: session_locked was cleared by reset()")

print("\n=== TEST 2: Session Lock Explicit Clear ===")
tracker.reset_session_lock()
print(f"After reset_session_lock() - session_locked: {tracker.session_locked} (should be FALSE)")

if not tracker.session_locked:
    print(" PASS: reset_session_lock() cleared the lock")
else:
    print(" FAIL: reset_session_lock() did not clear the lock")

print("\n=== TEST 3: Session() Full Reset ===")
tracker.session_locked = True
tracker.hard_fake_details = "Test"
print(f"Before reset_session() - session_locked: {tracker.session_locked}")

tracker.reset_session()
print(f"After reset_session() - session_locked: {tracker.session_locked} (should be FALSE)")

if not tracker.session_locked:
    print(" PASS: reset_session() fully reset including lock")
else:
    print(" FAIL: reset_session() did not clear lock")

print("\n=== ALL TESTS COMPLETED ===\n")
