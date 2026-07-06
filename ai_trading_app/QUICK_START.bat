@echo off
title AI Trading Pro - Quick Start
color 0A
echo.
echo  ****************************************
echo  *     AI Trading Pro - MetaTrader 5     *
echo  ****************************************
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo [OK] Python found

:: Install dependencies if needed
echo.
echo [*] Checking dependencies...
pip show PyQt6 >nul 2>&1
if errorlevel 1 (
    echo [*] Installing PyQt6...
    pip install PyQt6 requests beautifulsoup4 numpy pandas --quiet
)

:: Run the application
echo.
echo [STARTING] Launching AI Trading Pro...
echo.
python ai_trading_pro.py

pause
