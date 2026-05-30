@echo off
REM Backend Setup Script for Windows CMD
REM This script sets up the Python virtual environment and installs dependencies

echo ========================================
echo Backend Setup Script
echo ========================================
echo.

REM Check if Python is installed
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

python --version
echo [OK] Python found
echo.

REM Check if venv exists
if exist venv (
    echo Virtual environment already exists.
    set /p recreate="Do you want to recreate it? (y/N): "
    
    if /i "%recreate%"=="y" (
        echo Removing old virtual environment...
        rmdir /s /q venv
        echo [OK] Old virtual environment removed
    ) else (
        echo Using existing virtual environment
        echo.
        echo Activating virtual environment...
        call venv\Scripts\activate.bat
        
        echo Installing/updating dependencies...
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        
        echo.
        echo ========================================
        echo [OK] Setup Complete!
        echo ========================================
        echo.
        echo To start the server, run:
        echo   uvicorn app.main:app --reload
        echo.
        pause
        exit /b 0
    )
)

REM Create virtual environment
echo Creating virtual environment...
python -m venv venv

if not exist venv (
    echo [ERROR] Failed to create virtual environment
    pause
    exit /b 1
)

echo [OK] Virtual environment created
echo.

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo [OK] Virtual environment activated
echo.

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip
echo [OK] pip upgraded
echo.

REM Install dependencies
echo Installing dependencies from requirements.txt...
pip install -r requirements.txt

if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)

echo [OK] Dependencies installed
echo.

REM Verify installation
echo Verifying installation...
pip show fastapi >nul 2>&1 && echo   [OK] fastapi installed || echo   [ERROR] fastapi NOT installed
pip show uvicorn >nul 2>&1 && echo   [OK] uvicorn installed || echo   [ERROR] uvicorn NOT installed
pip show asyncssh >nul 2>&1 && echo   [OK] asyncssh installed || echo   [ERROR] asyncssh NOT installed
pip show pyyaml >nul 2>&1 && echo   [OK] pyyaml installed || echo   [ERROR] pyyaml NOT installed

echo.
echo ========================================
echo [OK] Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Make sure virtual environment is activated (you should see '(venv)' in prompt)
echo 2. Start the server:
echo      uvicorn app.main:app --reload
echo.
echo 3. Open browser:
echo      http://127.0.0.1:8000/docs
echo.
echo To activate virtual environment later:
echo   venv\Scripts\activate.bat
echo.
pause
