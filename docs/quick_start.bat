@echo off
REM Quick Start Script for SSH Connection Testing (Windows)
REM This script helps you quickly test your SSH connection to RunPod

echo ==========================================
echo SSH Connection Quick Start
echo ==========================================
echo.

REM Check if we're in the right directory
if not exist "backend" (
    echo ERROR: Please run this script from the project root directory
    exit /b 1
)

REM Step 1: Check Python
echo Step 1: Checking Python installation...
python --version >nul 2>&1
if %errorlevel% equ 0 (
    set PYTHON_CMD=python
    echo Python found
) else (
    python3 --version >nul 2>&1
    if %errorlevel% equ 0 (
        set PYTHON_CMD=python3
        echo Python3 found
    ) else (
        echo ERROR: Python not found. Please install Python 3.8 or higher.
        exit /b 1
    )
)
echo.

REM Step 2: Check/Create virtual environment
echo Step 2: Setting up virtual environment...
cd backend

if not exist "venv" (
    echo Creating virtual environment...
    %PYTHON_CMD% -m venv venv
    echo Virtual environment created
) else (
    echo Virtual environment already exists
)
echo.

REM Step 3: Activate virtual environment
echo Step 3: Activating virtual environment...
call venv\Scripts\activate.bat
echo Virtual environment activated
echo.

REM Step 4: Install dependencies
echo Step 4: Installing dependencies...
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
echo Dependencies installed
echo.

REM Step 5: Check asyncssh
echo Step 5: Verifying asyncssh installation...
pip show asyncssh >nul 2>&1
if %errorlevel% neq 0 (
    echo asyncssh not installed
    echo Installing asyncssh...
    pip install asyncssh
) else (
    echo asyncssh is installed
)
echo.

REM Step 6: Run connection test
echo Step 6: Running SSH connection test...
echo ==========================================
echo.

cd ..
python test_ssh_connection.py

echo.
echo ==========================================
echo Quick Start Complete!
echo ==========================================
pause
