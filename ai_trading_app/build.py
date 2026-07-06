"""
Build Script for AI Trading Application
Creates Windows executable using PyInstaller.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

# Project root
PROJECT_ROOT = Path(__file__).parent
DIST_DIR = PROJECT_ROOT / "dist"
BUILD_DIR = PROJECT_ROOT / "build"

# Application details
APP_NAME = "AI_Trading_Pro"
MAIN_SCRIPT = PROJECT_ROOT / "main.py"
ICON_FILE = PROJECT_ROOT / "assets" / "icon.ico"


def install_dependencies():
    """Install required packages for building."""
    print("Installing build dependencies...")
    
    packages = [
        "pyinstaller>=6.0.0",
        "PyQt6>=6.6.0",
        "requests>=2.31.0",
        "beautifulsoup4>=4.12.0",
    ]
    
    for package in packages:
        subprocess.run([sys.executable, "-m", "pip", "install", package, "--quiet"])
    
    print("Dependencies installed.")


def create_spec_file():
    """Create PyInstaller spec file."""
    
    hidden_imports = [
        "sklearn.utils._cython_blas",
        "sklearn.neighbors._typedefs",
        "sklearn.tree._optimize",
        "sklearn.tree._criterion",
        "sklearn.ensemble._gb",
        "sklearn.ensemble._forest",
        "sklearn.ensemble._hist_gradient_boosting",
        "sklearn.metrics._pairwise_distances_reduction",
        "sklearn.linear_model._cd_fast",
        "sklearn._loss._loss",
        "sklearn.metrics._scorer",
        "sklearn._config",
        "sklearn.preprocessing._data",
        "sklearn.utils._weight_vector",
        "tensorflow",
        "tensorflow.python",
        "tensorflow.python.eager",
        "tensorflow.python.keras",
    ]
    
    hidden_imports_str = ",\n    ".join(f'"{imp}"' for imp in hidden_imports)
    
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{MAIN_SCRIPT.as_posix()}'],
    pathex=['{PROJECT_ROOT.as_posix()}'],
    binaries=[],
    datas=[
        ('assets/*', 'assets'),
    ],
    hiddenimports=[
        {hidden_imports_str}
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'numpy',
        'pandas',
        'scipy',
        'tkinter',
        'test',
        'unittest',
        'jupyter',
        'ipython',
        'notebook',
        'PIL',
        'cv2',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='{APP_NAME}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='{ICON_FILE.as_posix()}' if os.path.exists('{ICON_FILE.as_posix()}') else None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='{APP_NAME}',
)
'''
    
    spec_file = PROJECT_ROOT / f"{APP_NAME}.spec"
    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    return spec_file


def build_executable():
    """Build the Windows executable."""
    print(f"Building {APP_NAME}...")
    
    # Clean previous builds
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    if BUILD_DIR.exists():
        shutil.rmtree(BUILD_DIR)
    
    # Create spec file
    spec_file = create_spec_file()
    print(f"Created spec file: {spec_file}")
    
    # Run PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        str(spec_file),
        "--clean",
        "--noconfirm",
    ]
    
    print("Running PyInstaller...")
    result = subprocess.run(cmd, cwd=PROJECT_ROOT)
    
    if result.returncode == 0:
        print(f"\\n✅ Build successful!")
        print(f"Executable location: {DIST_DIR / APP_NAME / f'{APP_NAME}.exe'}")
        
        # Create distribution package
        create_readme()
        print("\\n📦 Distribution package created in 'dist/AI_Trading_Pro/'")
    else:
        print(f"\\n❌ Build failed!")
        sys.exit(1)


def create_readme():
    """Create README for distribution."""
    readme_content = """# AI Trading Pro - MetaTrader 5

## Installation

1. Extract the ZIP file to your desired location
2. Make sure MetaTrader 5 (MT5) is installed on your computer
3. Run `AI_Trading_Pro.exe`

## Requirements

- Windows 10 or later
- MetaTrader 5 terminal installed
- Internet connection for real-time data

## Features

- **Technical Analysis**: Real-time chart-based predictions using multiple indicators
- **Fundamental Analysis**: News-based market sentiment analysis
- **AI Trading**: Automated trading with configurable strategies
- **Risk Management**: Built-in trailing stop, news filter, and position sizing
- **Professional UI**: Modern dark-themed interface

## How to Use

### 1. Connect to MT5
- Click "Connect to MT5" button
- Make sure MT5 terminal is running

### 2. Configure Settings
- Set your trading symbol (default: XAUUSD)
- Adjust lot size and risk parameters
- Enable/disable features as needed

### 3. Start Trading
- Click "START BOT" to begin automated trading
- Monitor positions in the Open Positions table
- View predictions in the Analysis tabs

### 4. Analysis Panels

#### Technical Analysis Tab
- RSI, MACD, Moving Averages
- Bollinger Bands, ADX, VWAP
- Signal strength and confidence

#### Fundamental Analysis Tab
- Economic calendar with high-impact events
- Currency sentiment analysis
- Market news feed

#### AI Prediction Tab
- Combined technical and fundamental analysis
- Trading recommendations
- Risk assessment

## Disclaimer

This software is provided for educational purposes only.
Trading forex carries a high level of risk.
Past performance is not indicative of future results.
Use at your own risk.

## Support

For issues and questions, please contact the developer.
"""
    
    readme_file = DIST_DIR / APP_NAME / "README.md"
    with open(readme_file, 'w', encoding='utf-8') as f:
        f.write(readme_content)


def create_simple_build():
    """Create a simple build without complex dependencies."""
    print("Creating simple build...")
    
    # Clean
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    
    # Create spec file with minimal imports
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[
        'PyQt6',
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'requests',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='AI_Trading_Pro',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='AI_Trading_Pro',
)
'''
    
    spec_file = PROJECT_ROOT / "AI_Trading_Pro.spec"
    with open(spec_file, 'w', encoding='utf-8') as f:
        f.write(spec_content)
    
    # Run PyInstaller
    subprocess.run([
        sys.executable, "-m", "PyInstaller",
        "AI_Trading_Pro.spec",
        "--clean", "--noconfirm"
    ], cwd=PROJECT_ROOT)
    
    # Clean up spec file
    if spec_file.exists():
        spec_file.unlink()
    
    print("Build complete!")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--simple":
        create_simple_build()
    else:
        install_dependencies()
        build_executable()
