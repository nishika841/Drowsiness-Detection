#!/bin/bash
# Setup script for macOS and Linux
# AI Driver Drowsiness Detection System

echo ""
echo "============================================================"
echo "  AI Driver Drowsiness Detection System - Setup for macOS/Linux"
echo "============================================================"
echo ""

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org/"
    exit 1
fi

echo "[1/5] Python found:"
python3 --version

# Create virtual environment
if [ ! -d "venv" ]; then
    echo ""
    echo "[2/5] Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "[2/5] Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "[3/5] Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"

# Install requirements
echo ""
echo "[4/5] Installing dependencies..."
echo "This may take a few minutes on first run..."
pip install -r requirements.txt -q
if [ $? -ne 0 ]; then
    echo "Error installing dependencies"
    echo "Try running: pip install -r requirements.txt"
    exit 1
fi
echo "✓ Dependencies installed"

# Launch the system
echo ""
echo "[5/5] Launching Drowsiness Detection System..."
echo ""
echo "============================================================"
python3 drowsiness_detector.py

# Keep terminal open if script exits
read -p "Press Enter to close..."
