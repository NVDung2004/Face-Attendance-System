"""Entry point for Face Attendance System."""

if __name__ == "__main__":
    import sys
    import os
    
    # Add current directory to path for imports
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    
    try:
        print("🚀 Initializing Face Attendance System...")
        
        # Import main GUI class
        from app.main_gui import FaceAttendanceGUI
        
        # Create and run application
        app = FaceAttendanceGUI()
        app.run()
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("📝 Make sure all required modules are installed:")
        print("   pip install -r requirements.txt")
        print(f"📁 Current directory: {current_dir}")
        
    except Exception as e:
        print(f"❌ Application Error: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        print("👋 Face Attendance System closed.")