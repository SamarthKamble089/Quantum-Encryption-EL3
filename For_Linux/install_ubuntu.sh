#!/usr/bin/env bash
# ==============================================================================
# QuantumVault — Ubuntu Linux Automated Setup Script
# Works on Ubuntu 20.04 LTS, 22.04 LTS, 24.04 LTS, and Debian-based distros
# ==============================================================================

set -e

echo "=========================================================="
echo "⚛️  QuantumVault — Installing Prerequisites for Ubuntu Linux"
echo "=========================================================="

# 1. Install system packages via APT
echo "[1/3] Installing system packages and Qt6/X11 dependencies..."
sudo apt update
sudo apt install -y python3 python3-pip python3-venv \
    libxcb-cursor0 libxcb-xinerama0 libxcb-xinput0 libxcb-shape0 \
    libxkbcommon-x11-0 libgl1-mesa-glx libegl1 xdg-utils

# 2. Setup Python Virtual Environment (recommended for Ubuntu 23.04+ / 24.04+ PEP 668)
echo "[2/3] Setting up Python virtual environment (venv)..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# 3. Install Python dependencies
echo "[3/3] Installing Python dependencies..."
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -r requirements.txt

# Make launcher scripts executable
chmod +x main.py new_main.py run_main.sh run_new_main.sh

echo ""
echo "=========================================================="
echo "✅ Setup Complete!"
echo ""
echo "To run QuantumVault (Standard Mode - Key & Decryption):"
echo "    ./run_main.sh    (or: ./venv/bin/python3 main.py)"
echo ""
echo "To run QuantumVault (Permanent Erasure Mode - No Recovery):"
echo "    ./run_new_main.sh (or: ./venv/bin/python3 new_main.py)"
echo "=========================================================="
