#!/usr/bin/env python
"""
Install test dependencies for Face Attendance System test suite

Usage:
    python install_test_deps.py          # Install all dependencies
    python install_test_deps.py minimal  # Install only essential packages
"""

import sys
import subprocess
from colorama import Fore, Style, init

init(autoreset=True)

# Essential packages for test suite
ESSENTIAL_PACKAGES = [
    'requests',           # HTTP requests to API
    'colorama',          # Colored console output
    'numpy',             # Array operations
    'opencv-python',     # Face detection
]

# Optional but recommended
OPTIONAL_PACKAGES = [
    'tensorflow',        # AI model inference
    'face_recognition',  # Face embedding
    'mediapipe',         # Face detection (alternative)
    'pillow',            # Image processing
]

def install_packages(packages, optional=False):
    """Install list of packages"""
    package_type = "Optional" if optional else "Essential"
    
    print(f"\n{Fore.CYAN}Installing {package_type} Packages{Style.RESET_ALL}")
    print("="*50)
    
    for package in packages:
        try:
            print(f"Installing {Fore.YELLOW}{package}{Style.RESET_ALL}...", end=" ")
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", package],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            print(f"{Fore.GREEN} Done{Style.RESET_ALL}")
        except subprocess.CalledProcessError:
            if optional:
                print(f"{Fore.YELLOW} Failed (optional){Style.RESET_ALL}")
            else:
                print(f"{Fore.RED} Failed{Style.RESET_ALL}")
                return False
    
    return True

def main():
    """Main installation routine"""
    print(f"\n{Fore.MAGENTA}")
    print("="*50)
    print(" Test Suite Dependency Installer")
    print("="*50)
    print(f"{Style.RESET_ALL}")
    
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    
    # Install essential packages
    if not install_packages(ESSENTIAL_PACKAGES):
        print(f"\n{Fore.RED} Installation failed - some essential packages could not be installed{Style.RESET_ALL}")
        return 1
    
    # Install optional packages (only if not minimal mode)
    if mode != "minimal":
        install_packages(OPTIONAL_PACKAGES, optional=True)
    
    print(f"\n{Fore.GREEN}")
    print("="*50)
    print(" Installation Complete!")
    print("="*50)
    print(f"{Style.RESET_ALL}")
    
    print(f"\n{Fore.CYAN}You can now run tests:{Style.RESET_ALL}")
    print(f"  python test_all.py quick          # Quick health check")
    print(f"  python test_all.py backend        # Backend API tests")
    print(f"  python test_comprehensive.py all  # Comprehensive tests")
    print(f"  python test_liveness.py real      # Liveness detection test")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
