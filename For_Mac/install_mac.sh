#!/usr/bin/env bash
# ==============================================================================
# QuantumVault — macOS Automated Setup Script
# Works on macOS (Apple Silicon M1/M2/M3/M4 & Intel Macs)
# ==============================================================================

set -e

echo "=========================================================="
echo "⚛️  QuantumVault — Installing Prerequisites for macOS"
echo "=========================================================="

# 1. Locate Python 3 (prefer Homebrew Python if available, else system python3)
echo "[1/4] Checking Python 3 installation..."
if command -v brew >/dev/null 2>&1; then
    if ! command -v python3 >/dev/null 2>&1; then
        echo "Installing Python 3 via Homebrew..."
        brew install python
    fi
fi

if ! command -v python3 >/dev/null 2>&1; then
    echo "❌ Error: python3 is not installed."
    echo "Please install Python 3.10+ from https://www.python.org/downloads/macos/"
    echo "Or via Homebrew: brew install python"
    exit 1
fi

PY_VER=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Found Python $PY_VER ($(which python3))"

# Verify Python >= 3.8
if ! python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)"; then
    echo "❌ Error: Python 3.8 or higher is required (found $PY_VER)."
    echo "Install modern Python via Homebrew: brew install python"
    exit 1
fi

# 2. Setup Python Virtual Environment
echo "[2/4] Setting up Python virtual environment (venv)..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi

# 3. Upgrade pip
echo "[3/4] Upgrading pip..."
./venv/bin/pip install --upgrade pip

# 4. Install Python dependencies
echo "[4/4] Installing PyQt6, cryptography, qiskit, and numpy..."
./venv/bin/pip install -r requirements.txt

# Ensure executable permissions
chmod +x main.py new_main.py run_main.sh run_new_main.sh 2>/dev/null || true

echo ""
echo "=========================================================="
echo "✅ macOS Setup Complete!"
echo ""
echo "To run QuantumVault (Standard Mode - Key & Decryption):"
echo "    ./run_main.sh"
echo ""
echo "To run QuantumVault (Permanent Erasure Mode - No Recovery):"
echo "    ./run_new_main.sh"
echo "=========================================================="
