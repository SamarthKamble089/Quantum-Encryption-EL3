#!/usr/bin/env bash
# ==============================================================================
# QuantumVault — Launch Permanent Erasure Mode GUI on Ubuntu Linux
# ==============================================================================

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
cd "$DIR"

# Prefer virtual environment python if present
if [ -f "venv/bin/python3" ]; then
    ./venv/bin/python3 new_main.py "$@"
else
    python3 new_main.py "$@"
fi
