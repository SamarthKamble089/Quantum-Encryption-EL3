#!/usr/bin/env bash
# ==============================================================================
# QuantumVault — Launch Standard Mode GUI on Ubuntu Linux
# ==============================================================================

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
cd "$DIR"

# Prefer virtual environment python if present
if [ -f "venv/bin/python3" ]; then
    ./venv/bin/python3 main.py "$@"
else
    python3 main.py "$@"
fi
