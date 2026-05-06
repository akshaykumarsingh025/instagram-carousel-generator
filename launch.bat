@echo off
title Instagram Carousel Generator
echo ============================================
echo  Instagram Carousel Generator
echo  Starting application...
echo ============================================
echo.

cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo ERROR: Python not found. Please install Python 3.10+ and add to PATH.
    pause
    exit /b 1
)

echo [1/3] Checking Python version...
python --version

echo.
echo [2/3] Checking dependencies...
pip show httpx >nul 2>nul
if %errorlevel% neq 0 (
    echo Installing missing dependencies...
    pip install -r carousel_generator\requirements.txt
    if %errorlevel% neq 0 (
        echo ERROR: Failed to install dependencies.
        pause
        exit /b 1
    )
)

echo.
echo [3/3] Launching application...
echo.
python -m carousel_generator

if %errorlevel% neq 0 (
    echo.
    echo Application exited with an error.
    pause
)
