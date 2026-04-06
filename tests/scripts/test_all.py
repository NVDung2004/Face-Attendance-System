#!/usr/bin/env python
"""
MASTER TEST RUNNER
===================

Runs all test suites for the Face Attendance System:
1. Backend API Integration Tests
2. Liveness Detection Tests
3. Comprehensive Functional Tests

Usage:
    python test_all.py [mode] [options]

Modes:
    all                     - Run all tests
    backend                 - Test backend API only
    liveness                - Test liveness detection
    comprehensive           - Test all system features
    quick                   - Quick sanity check
    help                    - Show this help

Examples:
    python test_all.py all              # Run all tests
    python test_all.py backend --verbose
    python test_all.py liveness real    # Test real face liveness
    python test_all.py quick            # Quick check
"""

import sys
import os
import subprocess
import time
from datetime import datetime
from colorama import Fore, Back, Style, init

init(autoreset=True)

class MasterTestRunner:
    """Run all test suites"""
    
    def __init__(self):
        self.test_dir = os.path.dirname(os.path.abspath(__file__))
        self.results = {
            'backend': {'passed': 0, 'failed': 0, 'status': 'pending'},
            'liveness': {'passed': 0, 'failed': 0, 'status': 'pending'},
            'comprehensive': {'passed': 0, 'failed': 0, 'status': 'pending'}
        }
        self.start_time = None
        self.end_time = None
    
    def _print_header(self, title: str):
        """Print section header"""
        print(f"\n{Fore.YELLOW}{Back.BLUE}")
        print("="*70)
        print(f" {title}")
        print("="*70)
        print(f"{Style.RESET_ALL}")
    
    def _print_footer(self):
        """Print footer"""
        print(f"\n{Fore.CYAN}{'='*70}{Style.RESET_ALL}")
    
    def run_backend_tests(self, verbose: bool = False):
        """Run backend API tests"""
        self._print_header("BACKEND API TESTS")
        
        cmd = [sys.executable, os.path.join(self.test_dir, 'test_backend_api.py'), 'all']
        if verbose:
            cmd.append('--verbose')
        
        try:
            result = subprocess.run(cmd, capture_output=False, timeout=300)
            self.results['backend']['status'] = 'completed'
            return result.returncode == 0
        except Exception as e:
            print(f"{Fore.RED}Error running backend tests: {e}{Style.RESET_ALL}")
            self.results['backend']['status'] = 'error'
            return False
    
    def run_liveness_tests(self, mode: str = 'real', args: list = None):
        """Run liveness detection tests"""
        self._print_header("LIVENESS DETECTION TESTS")
        
        cmd = [sys.executable, os.path.join(self.test_dir, 'test_liveness.py'), mode]
        if args:
            cmd.extend(args)
        
        try:
            result = subprocess.run(cmd, capture_output=False, timeout=600)
            self.results['liveness']['status'] = 'completed'
            return result.returncode == 0
        except Exception as e:
            print(f"{Fore.RED}Error running liveness tests: {e}{Style.RESET_ALL}")
            self.results['liveness']['status'] = 'error'
            return False
    
    def run_comprehensive_tests(self, test_type: str = 'all'):
        """Run comprehensive functional tests"""
        self._print_header("COMPREHENSIVE FUNCTIONAL TESTS")
        
        cmd = [sys.executable, os.path.join(self.test_dir, 'test_comprehensive.py'), test_type]
        
        try:
            result = subprocess.run(cmd, capture_output=False, timeout=300)
            self.results['comprehensive']['status'] = 'completed'
            return result.returncode == 0
        except Exception as e:
            print(f"{Fore.RED}Error running comprehensive tests: {e}{Style.RESET_ALL}")
            self.results['comprehensive']['status'] = 'error'
            return False
    
    def run_all_tests(self):
        """Run all test suites"""
        self.start_time = datetime.now()
        
        print(f"\n{Fore.MAGENTA}{Back.BLACK}")
        print("="*70)
        print(" FACE ATTENDANCE SYSTEM - COMPLETE TEST SUITE")
        print("="*70)
        print(f" Started: {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70)
        print(f"{Style.RESET_ALL}")
        
        # Test 1: Backend API
        print("\n[1/3] Running Backend API Tests...")
        backend_ok = self.run_backend_tests()
        
        # Test 2: Comprehensive
        print("\n[2/3] Running Comprehensive Tests...")
        comprehensive_ok = self.run_comprehensive_tests()
        
        # Test 3: Liveness (optional - ask user)
        print("\n[3/3] Running Liveness Detection Tests...")
        print(f"{Fore.YELLOW}Note: This requires webcam access{Style.RESET_ALL}")
        run_liveness = input("Run liveness tests? (y/n): ").strip().lower() == 'y'
        
        liveness_ok = True
        if run_liveness:
            liveness_ok = self.run_liveness_tests('real')
        
        self.end_time = datetime.now()
        self._print_summary()
    
    def run_quick_test(self):
        """Quick sanity check"""
        self.start_time = datetime.now()
        
        self._print_header("QUICK SANITY CHECK")
        
        # Just run backend health check
        cmd = [sys.executable, os.path.join(self.test_dir, 'test_backend_api.py'), '--check-server']
        
        try:
            result = subprocess.run(cmd, capture_output=False, timeout=30)
            success = result.returncode == 0
        except Exception as e:
            print(f"{Fore.RED}Error: {e}{Style.RESET_ALL}")
            success = False
        
        self.end_time = datetime.now()
        
        if success:
            print(f"\n{Fore.GREEN}{'='*70}")
            print(f" Server is healthy and ready for testing")
            print(f"{'='*70}{Style.RESET_ALL}\n")
        else:
            print(f"\n{Fore.RED}{'='*70}")
            print(f" Server health check failed")
            print(f"{'='*70}{Style.RESET_ALL}\n")
    
    def _print_summary(self):
        """Print test summary"""
        duration = (self.end_time - self.start_time).total_seconds()
        
        self._print_header("FINAL SUMMARY")
        
        total_suites = len(self.results)
        completed_suites = sum(1 for r in self.results.values() if r['status'] == 'completed')
        
        print(f"Total Test Suites: {total_suites}")
        print(f"Completed: {completed_suites}")
        
        print(f"\nResults by Suite:")
        for suite_name, result in self.results.items():
            status_icon = "" if result['status'] == 'completed' else ""
            status_color = Fore.GREEN if result['status'] == 'completed' else Fore.RED
            print(f"  {status_color}{status_icon} {suite_name.capitalize()}: {result['status']}{Style.RESET_ALL}")
        
        print(f"\nTotal Duration: {duration:.1f} seconds")
        print(f"Completed: {self.end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70 + "\n")
    
    def show_help(self):
        """Show help message"""
        print(__doc__)

def main():
    """Main entry point"""
    runner = MasterTestRunner()
    
    if len(sys.argv) < 2 or sys.argv[1] in ['all', 'full']:
        runner.run_all_tests()
    elif sys.argv[1] == 'quick':
        runner.run_quick_test()
    elif sys.argv[1] == 'backend':
        verbose = '--verbose' in sys.argv
        runner.run_backend_tests(verbose=verbose)
    elif sys.argv[1] == 'liveness':
        mode = sys.argv[2] if len(sys.argv) > 2 else 'real'
        extra_args = sys.argv[3:] if len(sys.argv) > 3 else None
        runner.run_liveness_tests(mode, extra_args)
    elif sys.argv[1] == 'comprehensive':
        test_type = sys.argv[2] if len(sys.argv) > 2 else 'all'
        runner.run_comprehensive_tests(test_type)
    elif sys.argv[1] in ['help', '--help', '-h']:
        runner.show_help()
    else:
        print(f"{Fore.RED}Unknown mode: {sys.argv[1]}{Style.RESET_ALL}")
        runner.show_help()

if __name__ == "__main__":
    main()
