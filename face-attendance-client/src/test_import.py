import sys
import traceback

print("Testing left_panel.py import...")

try:
    # Test 1: Execute file directly
    print("\n1. Executing file directly...")
    with open('app/components/left_panel.py', 'r', encoding='utf-8') as f:
        code = f.read()
    
    namespace = {}
    exec(code, namespace)
    
    if 'LeftPanelComponent' in namespace:
        print(" LeftPanelComponent found in namespace")
    else:
        print(" LeftPanelComponent NOT found")
        print("Available:", [k for k in namespace.keys() if not k.startswith('_')])
    
except Exception as e:
    print(f" Error executing file: {e}")
    traceback.print_exc()

print("\n2. Trying normal import...")
try:
    from app.components.left_panel import LeftPanelComponent
    print(" Import successful!")
except Exception as e:
    print(f" Import failed: {e}")
    traceback.print_exc()
