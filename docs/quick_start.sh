#!/bin/bash

# Quick Start Script for SSH Connection Testing
# This script helps you quickly test your SSH connection to RunPod

echo "=========================================="
echo "SSH Connection Quick Start"
echo "=========================================="
echo ""

# Check if we're in the right directory
if [ ! -d "backend" ]; then
    echo "❌ ERROR: Please run this script from the project root directory"
    exit 1
fi

# Step 1: Check Python
echo "Step 1: Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
    echo "✅ Python3 found: $(python3 --version)"
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
    echo "✅ Python found: $(python --version)"
else
    echo "❌ ERROR: Python not found. Please install Python 3.8 or higher."
    exit 1
fi
echo ""

# Step 2: Check/Create virtual environment
echo "Step 2: Setting up virtual environment..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# Step 3: Activate virtual environment
echo "Step 3: Activating virtual environment..."
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    # Windows
    source venv/Scripts/activate
else
    # Linux/Mac
    source venv/bin/activate
fi
echo "✅ Virtual environment activated"
echo ""

# Step 4: Install dependencies
echo "Step 4: Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo "✅ Dependencies installed"
echo ""

# Step 5: Check asyncssh
echo "Step 5: Verifying asyncssh installation..."
ASYNCSSH_VERSION=$(pip show asyncssh 2>/dev/null | grep Version | cut -d' ' -f2)
if [ -z "$ASYNCSSH_VERSION" ]; then
    echo "❌ ERROR: asyncssh not installed"
    echo "Installing asyncssh..."
    pip install asyncssh
else
    echo "✅ asyncssh version: $ASYNCSSH_VERSION"
fi
echo ""

# Step 6: Run connection test
echo "Step 6: Running SSH connection test..."
echo "=========================================="
echo ""

cd ..
$PYTHON_CMD test_ssh_connection.py

echo ""
echo "=========================================="
echo "Quick Start Complete!"
echo "=========================================="
