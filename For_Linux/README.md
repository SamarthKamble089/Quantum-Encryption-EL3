# ⚛️ QuantumVault — Ubuntu Linux Edition

Complete, exact Ubuntu Linux port of **QuantumVault** with identical cryptographic capabilities, native Ubuntu system font integration (`Ubuntu`, `DejaVu Sans`), and native FreeDesktop/Ubuntu file manager (`xdg-open`) support.

---

## 📁 Files in this Folder

| File | Description |
| :--- | :--- |
| `main.py` | **Standard Mode GUI** — Quantum file encryption with in-memory key generation & full decryption. |
| `new_main.py` | **Permanent Erasure Mode GUI** — Quantum encryption where the key is immediately destroyed; file becomes permanently irrecoverable. |
| `quantum_crypto.py` | **Quantum & Cryptographic Engine** — Qiskit 16-qubit superposition QRNG, BB84 protocol, AES-256-GCM AEAD, and DoD 5220.22-M 3-pass shredder. |
| `install_ubuntu.sh` | Automated 1-click installer for Ubuntu prerequisites & Python virtualenv. |
| `run_main.sh` | Shell launcher for Standard Mode (`main.py`). |
| `run_new_main.sh` | Shell launcher for Permanent Erasure Mode (`new_main.py`). |
| `requirements.txt` | Python dependencies (`PyQt6`, `cryptography`, `qiskit`, `numpy`). |

---

## 🚀 Quick Start on Ubuntu

### Option 1: Automatic 1-Click Setup (Recommended)
Open your terminal in this folder and run:
```bash
chmod +x install_ubuntu.sh run_main.sh run_new_main.sh main.py new_main.py
./install_ubuntu.sh
```

Then launch either mode:
```bash
# Standard Mode (with decryption & key generation)
./run_main.sh

# Permanent Erasure Mode (no key saved, irrecoverable)
./run_new_main.sh
```

---

### Option 2: Manual Setup

1. **Install system packages via APT:**
   ```bash
   sudo apt update
   sudo apt install -y python3 python3-pip python3-venv libxcb-cursor0 xdg-utils
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Python requirements:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the applications:**
   ```bash
   # Standard Mode:
   python3 main.py

   # Permanent Erasure Mode:
   python3 new_main.py
   ```

---

## 💡 Troubleshooting on Ubuntu

- **Wayland display issues**: If running on Ubuntu with Wayland and PyQt6 has windowing issues, force the X11 backend:
  ```bash
  QT_QPA_PLATFORM=xcb python3 main.py
  ```
- **Missing XCB library error**:
  ```bash
  sudo apt install -y libxcb-cursor0 libxcb-xinerama0
  ```
