# ⚛️ How Encryption Works in QuantumVault: Complete Technical & Visual Guide

> **Scope**: This document provides an exhaustive, visual, and mathematical explanation of how file encryption, quantum key distribution, and secure erasure operate in the **QuantumVault** engine ([`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py)).
>
> 💡 *To experience the interactive animated visualizer, open [`Understanding/index.html`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/Understanding/index.html) in your web browser, or run [`Understanding/visual_demo.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/Understanding/visual_demo.py) in your terminal.*

---

## 📑 Table of Contents
1. [High-Level Architecture Overview](#1-high-level-architecture-overview)
2. [Stage 1: Quantum Entropy Generation (Hadamard Superposition)](#2-stage-1-quantum-entropy-generation-hadamard-superposition)
3. [Stage 2: BB84 Quantum Key Distribution (QKD) Protocol](#3-stage-2-bb84-quantum-key-distribution-qkd-protocol)
4. [Stage 3: 96-Bit Quantum Nonce (IV) Generation](#4-stage-3-96-bit-quantum-nonce-iv-generation)
5. [Stage 4: AES-256-GCM Authenticated Encryption](#5-stage-4-aes-256-gcm-authenticated-encryption)
6. [Stage 5: `.qenc` Binary File Container Architecture](#6-stage-5-qenc-binary-file-container-architecture)
7. [Stage 6: DoD 5220.22-M 3-Pass Secure Overwrite Shredding](#7-stage-6-dod-522022-m-3-pass-secure-overwrite-shredding)
8. [Stage 7: Cryptographic Key Export (`.txt`)](#8-stage-7-cryptographic-key-export-txt)
9. [Decryption & Authentication Verification Flow](#9-decryption--authentication-verification-flow)
10. [End-to-End Cryptographic Sequence Diagram](#10-end-to-end-cryptographic-sequence-diagram)

---

## 1. High-Level Architecture Overview

QuantumVault blends **Quantum Information Theory** with **Modern Authenticated Symmetric Cryptography** and **Military-Grade Data Sanitization**:

```
                       ┌────────────────────────────────────────────────────────┐
                       │               ORIGINAL PLAINTEXT FILE                  │
                       │               "Secret confidential data"               │
                       └──────────────────────────┬─────────────────────────────┘
                                                  │
                                                  ▼
┌────────────────────────────────┐    ┌─────────────────────────────────────────┐
│   QISKIT QUANTUM ENGINE        │    │          AES-256-GCM CIPHER             │
│  - 16-Qubit Superposition      │───▶│  - 256-bit Quantum Key                  │
│  - BB84 Photon Polarization    │    │  - 96-bit Quantum Nonce (IV)            │
│  - Basis Sifting & QBER Check  │    │  - Confidentiality + Authentication Tag │
└────────────────────────────────┘    └───────────────────┬─────────────────────┘
                                                          │
                                                          ▼
                                      ┌─────────────────────────────────────────┐
                                      │        ENCRYPTED FILE (.qenc)           │
                                      │  [QENCv1 | Nonce | Ciphertext | Tag]    │
                                      └───────────────────┬─────────────────────┘
                                                          │
                                                          ▼
                                      ┌─────────────────────────────────────────┐
                                      │       DoD 5220.22-M SHREDDER            │
                                      │  Pass 1: 0x00 (Zeroes)                  │
                                      │  Pass 2: 0xFF (Ones)                    │
                                      │  Pass 3: Quantum Noise                  │
                                      │  Truncate to 0B -> Unlink File          │
                                      └───────────────────┬─────────────────────┘
                                                          │
                                                          ▼
                                      ┌─────────────────────────────────────────┐
                                      │       EXPORTED KEY FILE (.txt)          │
                                      │  Base64 Key + SHA256 Fingerprint + QBER │
                                      └─────────────────────────────────────────┘
```

---

## 2. Stage 1: Quantum Entropy Generation (Hadamard Superposition)

### The Quantum Theory
Classical computers use pseudo-random number generators (PRNGs) seeded by system clocks or mouse jitter, which are theoretically deterministic. QuantumVault leverages **quantum superposition** using Qiskit 2.x to harvest true non-deterministic entropy.

Each qubit begins in ground state $|0\rangle$. A **Hadamard Gate ($H$)** is applied:

$$H = \frac{1}{\sqrt{2}} \begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}$$

$$H|0\rangle = \frac{1}{\sqrt{2}}(|0\rangle + |1\rangle) = |+\rangle$$

For an $N$-qubit register ($N = 16$), the composite state vector is an equal superposition across all $2^{16} = 65,536$ basis states:

$$|\psi\rangle = \frac{1}{\sqrt{2^{16}}} \sum_{x=0}^{2^{16}-1} |x\rangle$$

```
   |0⟩ ───[ H ]─── 1/√2 (|0⟩ + |1⟩) ───[ ⚡ Measure ]───> Pure Random Bit (50% 0 / 50% 1)
   |0⟩ ───[ H ]─── 1/√2 (|0⟩ + |1⟩) ───[ ⚡ Measure ]───> Pure Random Bit (50% 0 / 50% 1)
   ...
   |0⟩ ───[ H ]─── 1/√2 (|0⟩ + |1⟩) ───[ ⚡ Measure ]───> Pure Random Bit (50% 0 / 50% 1)
```

### In Code (`quantum_crypto.py` lines 42-67):
```python
qc = QuantumCircuit(self.num_qubits)
qc.h(range(self.num_qubits))       # Apply Hadamard to all 16 qubits
sv = Statevector(qc)               # Form quantum statevector
samples = sv.sample_memory(num_circuits)  # Collapse wave function & sample bitstrings
```

---

## 3. Stage 2: BB84 Quantum Key Distribution (QKD) Protocol

When `use_bb84=True` (the default mode), QuantumVault executes the canonical **Bennett-Brassard 1984 (BB84)** quantum protocol to establish the symmetric key.

### Step-by-Step BB84 Execution:

| Step | Participant | Action | Description |
| :--- | :--- | :--- | :--- |
| **1. Bit & Basis Prep** | **Alice** | Prepares 512 raw quantum bits | Chooses random data bit $b \in \{0, 1\}$ and random basis $\theta_A \in \{+, \times\}$. |
| **2. State Encoding** | **Alice** | Encodes photons | In Rectilinear basis ($+$): $0 \to \|0\rangle$ ($0^\circ$), $1 \to \|1\rangle$ ($90^\circ$).<br>In Diagonal basis ($\times$): $0 \to \|+\rangle$ ($+45^\circ$), $1 \to \|-\rangle$ ($-45^\circ$). |
| **3. Quantum Transmission** | **Quantum Channel** | Photons travel across channel | If an eavesdropper (**Eve**) intercepts and measures, she collapses the photon state. |
| **4. Measurement** | **Bob** | Chooses random basis $\theta_B$ | Bob independently selects either $+$ or $\times$ with 50% probability to measure each photon. |
| **5. Sifting** | **Alice & Bob** | Public reconciliation | Alice and Bob publish their chosen bases (NOT the bit values). Where $\theta_A == \theta_B$, the bits are retained. Mismatched bases are discarded (~50% efficiency). |
| **6. QBER Detection** | **Alice & Bob** | Sacrificial error checking | Compare 20% sample of sifted bits. If error rate (QBER) $\ge 11\%$, eavesdropping is detected and key is aborted. |
| **7. Final Key Formation** | **Vault** | Key packing & stretching | The unrevealed 80% sifted bits are packed into a 256-bit (32-byte) key. |

```
ALICE:
Bits:   1   0   1   1   0   1   0   0
Bases:  +   +   x   +   x   x   +   x
State: |1⟩ |0⟩ |-⟩ |1⟩ |+⟩ |-⟩ |0⟩ |+⟩
        │   │   │   │   │   │   │   │  (Quantum Channel)
BOB:    ▼   ▼   ▼   ▼   ▼   ▼   ▼   ▼
Bases:  +   x   x   x   +   x   +   +
Result: 1   ?   1   ?   ?   1   0   ?
        │   │   │   │   │   │   │   │
SIFTING:
Match?  ✓   ✗   ✓   ✗   ✗   ✓   ✓   ✗
Sifted: 1       1           1   0       ==> Sifted Key: [1, 1, 1, 0]
```

### Why Eavesdropping (Eve) is Mathematically Impossible Without Detection:
According to the **Heisenberg Uncertainty Principle** and the **Quantum No-Cloning Theorem**:
- An unknown quantum state cannot be cloned without measurement.
- If Eve measures a photon in basis $+$, but Alice sent it in basis $\times$, Eve collapses the state.
- When Bob later measures in $\times$, he will only have a 50% chance of getting Alice's original bit.
- Across a 20% sample size, this forces the **Quantum Bit Error Rate (QBER)** up to ~25%.
- QuantumVault checks:
  ```python
  channel_status = "SECURE (No Eavesdropping Detected)" if qber < 11.0 else "WARNING (High QBER)"
  ```

---

## 4. Stage 3: 96-Bit Quantum Nonce (IV) Generation

To guarantee semantic security in AES-GCM:
- **Never reuse a key/nonce pair.**
- QuantumVault samples an independent 96-bit (12-byte) string from the quantum superposition simulator:
  ```python
  nonce_bytes, _ = self.q_engine.generate_quantum_bits(num_bits=96)
  nonce_bytes = nonce_bytes[:12]
  ```
- 96 bits is the optimal standard nonce size for GCM: it eliminates the need for GHASH computation on the IV itself.

---

## 5. Stage 4: AES-256-GCM Authenticated Encryption

**AES-256-GCM** (Advanced Encryption Standard in Galois/Counter Mode) provides **AEAD** (Authenticated Encryption with Associated Data).

### The Math Behind GCM:
1. **CTR Mode Stream Cipher (Confidentiality)**:
   - For block $i$, a counter block is constructed: $CB_i = \text{Nonce} \parallel \text{Counter}_i$.
   - Keystream block: $KS_i = \text{AES}_{Key}(CB_i)$.
   - Ciphertext block: $C_i = P_i \oplus KS_i$.
2. **GHASH Authenticator (Integrity & Authenticity)**:
   - Evaluates a polynomial in the Galois Field $\text{GF}(2^{128})$:
     $$H = \text{AES}_{Key}(0^{128})$$
     $$S = \sum_{i=1}^{m} C_i \cdot H^{m - i + 1} \pmod{x^{128} + x^7 + x^2 + x + 1}$$
   - Authentication Tag: $T = \text{MSB}_{128}(S \oplus \text{AES}_{Key}(\text{Nonce} \parallel 1))$.

If an attacker alters even **a single bit** of the ciphertext or nonce, the computed tag will not match $T$, and decryption will instantly abort with a cryptographic exception.

---

## 6. Stage 5: `.qenc` Binary File Container Architecture

When QuantumVault writes an encrypted file, it packages the payload into a strictly formatted binary layout:

```
+-----------------------------------------------------------------------------------------+
|                              QUANTUMVAULT .qenc BINARY FORMAT                           |
+-------------------+--------------------+------------------------+-----------------------+
|  MAGIC HEADER     |   QUANTUM NONCE    |       CIPHERTEXT       |       GCM TAG         |
|     (6 Bytes)     |     (12 Bytes)     |       (N Bytes)        |      (16 Bytes)       |
+-------------------+--------------------+------------------------+-----------------------+
|  0x51 45 4E 43    |  0x7A 9F 12 C4 ... |  0xD3 4B 89 21 EA ...  |  0x1B E4 90 A2 77 ... |
|   "QENCv1"        |  Quantum IV (96b)  |  Encrypted Payload     |  Galois Auth Tag      |
+-------------------+--------------------+------------------------+-----------------------+
```

### Exact Byte Offsets:
- **Bytes `0` to `5`**: `b"QENCv1"` (Validates file identity).
- **Bytes `6` to `17`**: 12-byte Quantum Nonce.
- **Bytes `18` to `EOF - 16`**: Encrypted payload ciphertext.
- **Bytes `EOF - 16` to `EOF`**: 16-byte Galois GHASH authentication tag.

---

## 7. Stage 6: DoD 5220.22-M 3-Pass Secure Overwrite Shredding

Standard filesystem deletion (`os.remove()` or pressing "Delete") simply unlinks the directory pointer; the actual data magnetic or flash charge remains readable by forensic tools like photorec or FTK Imager.

QuantumVault implements the United States Department of Defense **DoD 5220.22-M** sanitization standard before unlinking:

```
Pass 1: Overwrite with 0x00 (All Zeros)        [00 00 00 00 00 00 00 00] -> fsync()
Pass 2: Overwrite with 0xFF (All Ones)         [FF FF FF FF FF FF FF FF] -> fsync()
Pass 3: Overwrite with Quantum Noise (os.urandom) [A4 1F 7C E9 32 88 5B 01] -> fsync()
Pass 4: File Truncation to 0 Bytes             Size = 0 bytes            -> fsync()
Pass 5: Filesystem Unlink                      Directory inode unlinked
```

### Safety Architecture (Atomic Replacement):
To prevent data loss if a power cut or crash occurs mid-encryption:
1. Plaintext is read.
2. Encrypted data is written to a temporary file: `<target>.qenc_tmp`.
3. Only after the `.qenc_tmp` file is safely flushed to disk does `SecureShredder` overwrite the original file.
4. `.qenc_tmp` is atomically renamed to `.qenc`.

---

## 8. Stage 7: Cryptographic Key Export (`.txt`)

Quantum keys are automatically written to `<filename>_quantum_key.txt`:

```text
================================================================================
QUANTUMVAULT - QUANTUM CRYPTOGRAPHIC KEY EXPORT
================================================================================
Generated Timestamp : 2026-10-19 21:45:00 UTC
Original File Name  : sample_data.txt
Encrypted File Path : sample_data.txt.qenc
Key Fingerprint     : SHA256:7e4a6d1...

--------------------------------------------------------------------------------
QUANTUM SIMULATION METRICS
--------------------------------------------------------------------------------
Quantum Engine      : BB84 Quantum Key Distribution
Superposition State : Hadamard H|0>
Qubit Entropy       : 8.0 bits/byte
BB84 QBER           : 0.00%
Channel Status      : SECURE (No Eavesdropping Detected)

--------------------------------------------------------------------------------
SECRET QUANTUM KEY (Keep Safe!)
--------------------------------------------------------------------------------
QUANTUM_KEY_BASE64:
xHSxm6kpAOBL7y7RuHDXDtGZQIb9TTPY7rq/5YqF3pU=
```

---

## 9. Decryption & Authentication Verification Flow

The decryption workflow in QuantumVault is handled by `QuantumFileCryptor.decrypt_file()` ([`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py#L329-L392)). It implements an atomic, tamper-proof verification pipeline:

```mermaid
flowchart TD
    A[Encrypted File: file.qenc] --> B[Read First 6 Bytes]
    B --> C{Header == 'QENCv1'?}
    C -- No --> ERR1[Reject: Invalid File Format Exception]
    C -- Yes --> D[Read 12-Byte Nonce: Offset 6 to 17]
    D --> E[Read Remaining Stream: Ciphertext + 16B GHASH Tag]
    F[User Key / file_quantum_key.txt] --> G[Parse 'QUANTUM_KEY_BASE64:']
    G --> H[base64.b64decode to Raw Bytes]
    H --> I{Key Length == 32 Bytes?}
    I -- No --> ERR2[Reject: Invalid Key Length Exception]
    I -- Yes --> J[Initialize AESGCM Cipher with 256-bit Key]
    E --> J
    D --> J
    J --> K{Verify Galois Field GF 2^128 GHASH Tag}
    K -- Tag Mismatch / Bit Flip --> ERR3[Reject: Authentication Failed / Tampered Data]
    K -- Tag Matches --> L[AES-CTR Stream Plaintext Recovery]
    L --> M[Resolve Output Path: Strip .qenc]
    M --> N[Write Restored File to Disk & fsync]
    N --> O{delete_encrypted == True?}
    O -- Yes --> P[Unlink .qenc Container]
    O -- No --> Q[Decryption Completed Successfully]
```

### Detailed Decryption Stages:

1. **Key Extraction & Decoding**:
   - The user passes either a raw 44-character Base64 key or the path to a `_quantum_key.txt` file.
   - If a file path is provided, the engine parses lines after `QUANTUM_KEY_BASE64:`:
     ```python
     if "QUANTUM_KEY_BASE64:" in content:
         lines = content.split("QUANTUM_KEY_BASE64:")[1].strip().splitlines()
         key_b64 = lines[0].strip()
     ```
   - The string is decoded: `key_bytes = base64.b64decode(key_b64)`.
   - Length check: Must be exactly 32 bytes (256 bits). If not, raises `ValueError("Invalid key length")`.

2. **File Container Header Inspection**:
   - The first 6 bytes are read from `.qenc`:
     ```python
     magic = f.read(len(self.MAGIC_HEADER))  # 6 bytes
     if magic != self.MAGIC_HEADER:  # b"QENCv1"
         raise ValueError("Invalid file format. Header magic bytes do not match QuantumVault .qenc header.")
     ```

3. **Stream Slicing**:
   - Next 12 bytes: `nonce_bytes = f.read(12)` (96-bit Quantum Nonce).
   - Remaining bytes: `ciphertext_and_tag = f.read()` ($N$ bytes ciphertext + 16 bytes authentication tag).

4. **AEAD Galois/Counter Mode Decryption**:
   - `AESGCM(key_bytes).decrypt(nonce_bytes, ciphertext_and_tag, None)`
   - Computes GHASH polynomial over the ciphertext in $\text{GF}(2^{128})$:
     $$S = \sum_{i=1}^{m} C_i \cdot H^{m - i + 1} \pmod{x^{128} + x^7 + x^2 + x + 1}$$
   - Compares computed tag against the 16-byte stored tag.
   - If valid, XORs keystream to recover original bytes.
   - If invalid (even 1 bit flipped or wrong key), immediately raises `ValueError("Decryption failed! Invalid Quantum Key or corrupted file payload.")`.

5. **Output Path Resolution**:
   - Default: If `enc_file_path` ends with `.qenc`, strips `.qenc` (e.g. `document.docx.qenc` $\to$ `document.docx`).
   - Otherwise appends `.decrypted`.
   - Writes plaintext bytes to disk.

---

## 10. End-to-End Cryptographic Sequence Diagrams

### Encryption Sequence:
```mermaid
sequenceDiagram
    autonumber
    actor User
    participant GUI as QuantumVault GUI / CLI
    participant Engine as QuantumEngine (Qiskit)
    participant AES as AES-256-GCM
    participant Disk as File System & Shredder

    User->>GUI: Request File Encryption
    GUI->>Engine: simulate_bb84_protocol(512 bits)
    Note over Engine: Hadamard Gates & Photon Polarization
    Engine-->>GUI: 256-bit Key (32 bytes) + Metrics
    GUI->>Engine: generate_quantum_bits(96 bits)
    Engine-->>GUI: 96-bit Nonce (12 bytes)
    GUI->>Disk: Read original plaintext bytes
    GUI->>AES: Encrypt(Nonce, Plaintext, Key)
    AES-->>GUI: Ciphertext + 16-byte GHASH Auth Tag
    GUI->>Disk: Write temporary file (file.qenc_tmp)
    Note over Disk: DoD 5220.22-M 3-Pass Overwrite
    GUI->>Disk: Pass 1: 0x00 | Pass 2: 0xFF | Pass 3: Random Noise
    GUI->>Disk: Truncate to 0 bytes & unlink original file
    GUI->>Disk: Rename file.qenc_tmp -> file.qenc
    GUI->>Disk: Write file_quantum_key.txt
    GUI-->>User: Encryption Complete with Key & Quantum Metrics
```

### Decryption Sequence:
```mermaid
sequenceDiagram
    autonumber
    actor User
    participant GUI as QuantumVault GUI / CLI
    participant Cryptor as QuantumFileCryptor
    participant AES as AES-256-GCM
    participant Disk as File System

    User->>GUI: Request File Decryption(file.qenc, key_file_or_b64)
    GUI->>Cryptor: decrypt_file(file.qenc, key)
    Note over Cryptor: Parse & base64.b64decode key -> 32B check
    Cryptor->>Disk: Open file.qenc & read first 6 bytes
    Disk-->>Cryptor: Header bytes
    Note over Cryptor: Validate magic == b"QENCv1"
    Cryptor->>Disk: Read 12B Nonce & (Ciphertext + 16B Tag)
    Disk-->>Cryptor: Raw stream bytes
    Cryptor->>AES: decrypt(nonce, ciphertext_and_tag, None)
    Note over AES: GHASH verification in GF(2^128)
    alt Tag Verified Successfully
        AES-->>Cryptor: Original Plaintext Bytes
        Cryptor->>Disk: Write restored plaintext file (e.g. file.txt)
        Cryptor-->>GUI: Success (restored_path)
        GUI-->>User: File Decrypted & Authenticated Cleanly!
    else Authentication Tag Mismatch / Tampered Bit
        AES-->>Cryptor: Cryptographic Exception
        Cryptor-->>GUI: ValueError("Decryption failed! Invalid Key or corrupted payload")
        GUI-->>User: Error Alert: Data Tampered or Key Mismatch!
    end
```

