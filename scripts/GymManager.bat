@echo off
title Gym Manager - Starting...

echo.
echo ========================================
echo        GYM MANAGEMENT SYSTEM
echo            Starting Up...
echo ========================================
echo.

REM Change to the app directory
cd /d "%~dp0\.."

REM Run the startup script
python scripts\start_gym_manager.py

REM Keep window open if there's an error
if errorlevel 1 (
    echo.
    echo ========================================
    echo    ERROR: Failed to start Gym Manager
    echo ========================================
    echo.
    pause
)