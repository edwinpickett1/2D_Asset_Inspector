#!/bin/bash
echo "2D Asset Inspector"
echo "================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.6 or later"
    exit 1
fi

# Check if Pillow is installed
if ! python3 -c "import PIL" &> /dev/null; then
    echo "Pillow library not found. Installing..."
    pip3 install Pillow
    if [ $? -ne 0 ]; then
        echo "Error: Failed to install Pillow"
        echo "Please run: pip3 install Pillow"
        exit 1
    fi
fi

# Run the asset inspector
echo
echo "Starting 2D Asset Inspector..."
python3 asset_inspector.py
