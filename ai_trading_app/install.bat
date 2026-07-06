@echo off
echo ================================================
echo   AI Trading Pro - Installation Script
echo ================================================
echo.

echo [1/3] Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

echo Python found!
echo.

echo [2/3] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo.
echo [3/3] Building executable...
python build.py --simple

if errorlevel 1 (
    echo.
    echo ERROR: Build failed
    pause
    exit /b 1
)

echo.
echo ================================================
echo   Installation Complete!
echo ================================================
echo.
echo To run the application:
echo   - Double click AI_Trading_Pro.exe in dist/AI_Trading_Pro/
echo   - Or run: python main.py
echo.
echo Make sure MetaTrader 5 is installed and running!
echo.
pause
