"""
Quick Launcher for AI Trading Pro
Run this file to start the application.
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    # Check if PyQt6 is available
    try:
        from PyQt6.QtWidgets import QApplication
    except ImportError:
        print("PyQt6 is not installed. Installing...")
        os.system(f"{sys.executable} -m pip install PyQt6")
        from PyQt6.QtWidgets import QApplication
        
    # Import and run main
    from main import main
    main()
