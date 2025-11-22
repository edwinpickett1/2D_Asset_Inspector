@echo off
echo 2D Asset Inspector
echo =================

:: Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.6 or later from https://python.org
    pause
    exit /b 1
)

:: Check if Pillow is installed
python -c "import PIL" >nul 2>&1
if %errorlevel% neq 0 (
    echo Pillow library not found. Installing...
    pip install Pillow
    if %errorlevel% neq 0 (
        echo Error: Failed to install Pillow
        echo Please run: pip install Pillow
        pause
        exit /b 1
    )
)

:: Run the asset inspector
echo.
echo Starting 2D Asset Inspector...
python asset_inspector.py

pause
