# ⚛️ QuantumVault: Quantum Cryptographic File Encryption & Secure Erasure System

**QuantumVault** is a Python application that simulates Quantum Computation (Qiskit Quantum Circuits & BB84 Quantum Key Distribution) for file and directory encryption paired with DoD 5220.22-M 3-pass secure file shredding.

---

## 🌟 Key Features

1. **Quantum Key Generation (Qiskit Superposition Simulator)**:
   - Uses Qiskit 2.x `QuantumCircuit` and `Statevector` sampling to place 16-qubit registers into equal superposition states:
     $$\mid\psi\rangle = \frac{1}{\sqrt{2^N}} \sum_{x=0}^{2^N-1} \mid x\rangle$$
   - Extracts non-deterministic quantum entropy bits for high-entropy AES-256 keys and nonces.

2. **BB84 Quantum Key Distribution (QKD Protocol)**:
   - Simulates Quantum Key Exchange between Alice & Bob using random measurement bases ($+$ Rectilinear, $\times$ Diagonal).
   - Performs basis sifting and Quantum Bit Error Rate (QBER) eavesdropper detection.

3. **AES-256-GCM Authenticated Cipher**:
   - Encrypts payload with Galois/Counter Mode (GCM) ensuring confidentiality and tamper resistance.

4. **DoD 5220.22-M 3-Pass Secure Overwrite Shredder**:
   - Overwrites the original target file bytes in 3 passes before deletion:
     - **Pass 1**: Zero bytes (`0x00`)
     - **Pass 2**: One bytes (`0xFF`)
     - **Pass 3**: Quantum noise bytes
   - Flushes and truncates the file to 0 bytes before unlinking. Ensures raw disk recovery tools cannot retrieve the original file.

5. **Key Export (`.txt`)**:
   - Automatically outputs a `.txt` key report containing the Base64 key, SHA-256 fingerprint, quantum execution metrics, and decryption instructions.

6. **Interactive Desktop GUI & CLI**:
   - Built with **PyQt6** featuring a Sci-Fi dark theme, file workspace explorer tree, live progress logs, and quantum circuit visualizer tab.

---

## 🚀 How to Run

### 1. Launch PyQt6 GUI Application
```bash
python quantum_vault.py
# or
python main.py
```

### 2. Run CLI Mode
**Encrypt & Securely Replace File:**
```bash
python quantum_vault.py --encrypt demo_file.txt
```

**Encrypt Without Deleting Original:**
```bash
python quantum_vault.py --encrypt demo_file.txt --no-shred
```

**Decrypt File using Key TXT File:**
```bash
python quantum_vault.py --decrypt demo_file.txt.qenc --key demo_file_quantum_key.txt
```

**Encrypt Entire Directory/Child Folders:**
```bash
python quantum_vault.py --encrypt my_subfolder
```

---

## 📁 Repository Structure

- [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/Third/quantum_crypto.py): Quantum simulation engine, BB84 protocol, AES-256-GCM, and DoD shredder.
- [`gui_app.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/Third/gui_app.py): PyQt6 desktop user interface with file workspace tree.
- [`quantum_vault.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/Third/quantum_vault.py): Unified launcher for GUI and CLI modes.
- [`main.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/Third/main.py): Entry point script.
