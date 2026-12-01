# ⚛️ QuantumVault — macOS Edition

Complete macOS port of **QuantumVault** (compatible with both **Apple Silicon M1/M2/M3/M4** and **Intel Macs**) with identical cryptographic capabilities, native macOS typography (`Helvetica Neue`, `SF Pro Text`), and native **Finder** (`open -R`) integration.

---

## 📁 Files in this Folder

| File | Description |
| :--- | :--- |
| `main.py` | **Standard Mode GUI** — Quantum file encryption with in-memory key generation & full decryption. |
| `new_main.py` | **Permanent Erasure Mode GUI** — Quantum encryption where the key is immediately destroyed; file becomes permanently irrecoverable. |
| `quantum_crypto.py` | **Quantum & Cryptographic Engine** — Qiskit 16-qubit superposition QRNG, BB84 protocol, AES-256-GCM AEAD, and DoD 5220.22-M 3-pass shredder. |
| `install_mac.sh` | Automated 1-click installer creating a Python virtual environment (`venv`) and installing all packages. |
| `run_main.sh` | Shell launcher for Standard Mode (`main.py`). |
| `run_new_main.sh` | Shell launcher for Permanent Erasure Mode (`new_main.py`). |
| `requirements.txt` | Python dependencies (`PyQt6`, `cryptography`, `qiskit`, `numpy`). |
| `instruction.txt` | Quick Terminal command reference. |

---

## 🚀 Quick Start on macOS

### Option 1: Automatic 1-Click Setup (Recommended)
Open **Terminal** in this folder and run:
```bash
chmod +x install_mac.sh run_main.sh run_new_main.sh main.py new_main.py
./install_mac.sh
```

Then launch either mode:
```bash
# Standard Mode (with decryption & key generation)
./run_main.sh

# Permanent Erasure Mode (no key saved, irrecoverable)
./run_new_main.sh
```

*(After the first setup, you only need `./run_main.sh` or `./run_new_main.sh` every time you want to run the app!)*

---

### Option 2: Manual Setup

1. **Create and activate a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install Python requirements:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Run the applications:**
   ```bash
   # Standard Mode:
   python3 main.py

   # Permanent Erasure Mode:
   python3 new_main.py
   ```

---

## 💡 Troubleshooting on macOS

- **Missing Xcode Command Line Tools (`xcrun` error)**:
  ```bash
  xcode-select --install
  ```
- **Python 3 not found or version < 3.8**:
  Install modern Python via [Homebrew](https://brew.sh/):
  ```bash
  brew install python
  ```
  Or download the official macOS installer from [python.org](https://www.python.org/downloads/macos/).
