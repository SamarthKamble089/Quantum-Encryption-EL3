#!/usr/bin/env bash
# ==============================================================================
# QuantumVault — Ubuntu Linux Automated Setup Script
# Works on Ubuntu 20.04 LTS, 22.04 LTS, 24.04 LTS, and Debian-based distros
# ==============================================================================

set -e

echo "=========================================================="
echo "⚛️  QuantumVault — Installing Prerequisites for Ubuntu Linux"
echo "=========================================================="

# 1. Enable Ubuntu Universe repository (needed for python3-venv & pip)
echo "[1/4] Enabling Universe repository..."
sudo apt update -y
sudo apt install -y software-properties-common 2>/dev/null || true
sudo add-apt-repository -y universe 2>/dev/null || true
sudo apt update -y

# 2. Install core Python & GUI dependencies
echo "[2/4] Installing system packages and GUI dependencies..."
sudo apt install -y python3 python3-pip python3-venv libgl1 libegl1 libxkbcommon-x11-0 xdg-utils

# Install optional Qt6 X11 support packages (ignore if already provided)
sudo apt install -y libxcb-cursor0 libxcb-xinerama0 2>/dev/null || true

# 3. Setup Python Virtual Environment (recommended for Ubuntu PEP 668)
echo "[3/4] Setting up Python environment..."
if python3 -m venv venv 2>/dev/null; then
    PIP_CMD="./venv/bin/pip"
else
    echo "Notice: python3-venv not available, using pip directly..."
    PIP_CMD="python3 -m pip"
fi

# 4. Install Python dependencies
echo "[4/4] Installing Python requirements..."
if [ "$PIP_CMD" = "./venv/bin/pip" ]; then
    ./venv/bin/pip install --upgrade pip
    ./venv/bin/pip install -r requirements.txt
else
    python3 -m pip install --upgrade pip --break-system-packages 2>/dev/null || python3 -m pip install --upgrade pip 2>/dev/null || true
    python3 -m pip install --break-system-packages -r requirements.txt 2>/dev/null || python3 -m pip install -r requirements.txt
fi

# Ensure executable permissions
chmod +x main.py new_main.py run_main.sh run_new_main.sh 2>/dev/null || true

echo ""
echo "=========================================================="
echo "✅ Setup Complete!"
echo ""
echo "To run QuantumVault (Standard Mode - Key & Decryption):"
echo "    ./run_main.sh"
echo ""
echo "To run QuantumVault (Permanent Erasure Mode - No Recovery):"
echo "    ./run_new_main.sh"
echo "=========================================================="
