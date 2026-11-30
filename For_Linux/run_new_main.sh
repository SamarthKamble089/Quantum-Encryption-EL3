#!/usr/bin/env bash
# ==============================================================================
# QuantumVault — Launch Permanent Erasure Mode GUI on Ubuntu Linux
# ==============================================================================

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
cd "$DIR"

# Prefer virtual environment python if present
if [ -f "venv/bin/python3" ]; then
    PY_BIN="./venv/bin/python3"
else
    PY_BIN="python3"
fi

# Quick check if PyQt6 is available
if ! "$PY_BIN" -c "import PyQt6" >/dev/null 2>&1; then
    echo "⚠️  PyQt6 or required dependencies are not installed."
    echo "Please run the setup script first:"
    echo "    ./install_ubuntu.sh"
    echo "Or manually install:"
    echo "    pip3 install -r requirements.txt"
    exit 1
fi

"$PY_BIN" new_main.py "$@"
