# ⚛️ QuantumVault: Complete Technical Workflow of Encryption & Decryption

> **Overview**: This document explains the exact step-by-step workflow of both **Encryption** and **Decryption** in the **QuantumVault** system based on the codebase ([`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py), [`quantum_vault.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_vault.py), and [`gui_app.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/gui_app.py)).
> It covers the quantum state mechanics, key distribution protocols, authenticated symmetric cryptography, binary file container specifications, and secure disk sanitization routines.

---

## 📑 Table of Contents
1. [System Architecture & Component Roles](#1-system-architecture--component-roles)
2. [End-to-End Encryption Workflow](#2-end-to-end-encryption-workflow)
   - [Phase 1: Input Target Validation](#phase-1-input-target-validation)
   - [Phase 2: Quantum Entropy & Key Generation](#phase-2-quantum-entropy--key-generation)
   - [Phase 3: Quantum Nonce (IV) Generation](#phase-3-quantum-nonce-iv-generation)
   - [Phase 4: AES-256-GCM AEAD Encryption](#phase-4-aes-256-gcm-aead-encryption)
   - [Phase 5: Atomic Staging & `.qenc` Container Assembly](#phase-5-atomic-staging--qenc-container-assembly)
   - [Phase 6: DoD 5220.22-M 3-Pass Secure Overwrite Shredding](#phase-6-dod-522022-m-3-pass-secure-overwrite-shredding)
   - [Phase 7: Cryptographic Key Export (`_quantum_key.txt`)](#phase-7-cryptographic-key-export-_quantum_keytxt)
3. [End-to-End Decryption Workflow](#3-end-to-end-decryption-workflow)
   - [Phase 1: Encrypted File & Key Source Acquisition](#phase-1-encrypted-file--key-source-acquisition)
   - [Phase 2: Key Ingestion, Extraction & Base64 Decoding](#phase-2-key-ingestion-extraction--base64-decoding)
   - [Phase 3: Magic Header Validation (`QENCv1`)](#phase-3-magic-header-validation-qencv1)
   - [Phase 4: Binary Stream Slicing (Nonce, Ciphertext, Tag)](#phase-4-binary-stream-slicing-nonce-ciphertext-tag)
   - [Phase 5: AES-256-GCM AEAD Authentication & Decryption](#phase-5-aes-256-gcm-aead-authentication--decryption)
   - [Phase 6: Plaintext Output Path Resolution & Write](#phase-6-plaintext-output-path-resolution--write)
   - [Phase 7: Optional Secure Cleanup of `.qenc`](#phase-7-optional-secure-cleanup-of-qenc)
4. [Binary Container Layout (`.qenc`) & Byte Specifications](#4-binary-container-layout-qenc--byte-specifications)
5. [Key File Specification (`_quantum_key.txt`)](#5-key-file-specification-_quantum_keytxt)
6. [Mathematical & Quantum Foundations](#6-mathematical--quantum-foundations)
   - [Hadamard Superposition](#hadamard-superposition)
   - [BB84 QKD Protocol, Sifting & QBER Calculation](#bb84-qkd-protocol-sifting--qber-calculation)
   - [Galois/Counter Mode (GCM) GHASH Authentication Polynomial](#galoiscounter-mode-gcm-ghash-authentication-polynomial)
   - [DoD 5220.22-M Overwrite Standard](#dod-522022-m-overwrite-standard)
7. [Security Guarantees & Tamper Resistance](#7-security-guarantees--tamper-resistance)
8. [Error Handling & Failure Modes Matrix](#8-error-handling--failure-modes-matrix)
9. [Visual Sequence Diagrams](#9-visual-sequence-diagrams)
10. [Code Mapping Reference Table](#10-code-mapping-reference-table)

---

## 1. System Architecture & Component Roles

QuantumVault is built upon a modular architecture consisting of three primary layers:

```
┌──────────────────────────────────────────────────────────────────────────┐
│                             PRESENTATION LAYER                           │
│   • gui_app.py (PyQt6 Sci-Fi Desktop GUI with Threaded Workers)          │
│   • quantum_vault.py (Headless Command Line Interface / CLI)             │
└────────────────────────────────────┬─────────────────────────────────────┘
                                     │
                                     ▼
┌──────────────────────────────────────────────────────────────────────────┐
│                         CORE ORCHESTRATION LAYER                         │
│                         class QuantumFileCryptor                         │
│   • encrypt_file() / encrypt_folder()                                    │
│   • decrypt_file() / decrypt_folder()                                    │
└──────────────┬─────────────────────┬──────────────────────┬──────────────┘
               │                     │                      │
               ▼                     ▼                      ▼
┌──────────────────────────┐ ┌───────────────┐ ┌───────────────────────────┐
│      QUANTUM ENGINE      │ │ AES-256-GCM   │ │      SECURE SHREDDER      │
│   class QuantumEngine    │ │ Cryptography  │ │   class SecureShredder    │
│ • Qiskit Superposition   │ │ AEAD Cipher   │ │ • DoD 5220.22-M 3-Pass    │
│ • BB84 Protocol Simulator│ │ • 256-bit Key │ │ • 0x00, 0xFF, PRNG Noise  │
│ • Basis Sifting & QBER   │ │ • 96-bit Nonce│ │ • fsync() & 0-byte unlink │
└──────────────────────────┘ └───────────────┘ └───────────────────────────┘
```

### Module Responsibilities:
- [`QuantumEngine`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py#L26-L149): Generates true non-deterministic entropy via Qiskit 2.x statevector simulation or executes the BB84 Quantum Key Distribution protocol.
- [`SecureShredder`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py#L151-L202): Performs DoD 5220.22-M multi-pass overwrites before file removal to prevent magnetic and flash remnant recovery.
- [`QuantumFileCryptor`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py#L204-L431): The cryptographic controller handling file IO, container packaging, AES-GCM operations, key file generation, and file restoration.
- [`QuantumVaultApp`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/gui_app.py#L354-L818) & [`run_cli()`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_vault.py#L52-L111): User interfaces dispatching jobs to background worker threads.

---

## 2. End-to-End Encryption Workflow

The encryption process converts a plaintext file into a secure `.qenc` container while outputting a credentials file (`_quantum_key.txt`) and securely sanitizing the original file.

```
Original Plaintext File
         │
         ▼
[Step 1: Check File Exists]
         │
         ▼
[Step 2: Generate 256-bit Key via BB84 or Superposition]
         │
         ▼
[Step 3: Generate 96-bit Quantum Nonce]
         │
         ▼
[Step 4: Read Plaintext & AES-256-GCM Encrypt]
         │
         ▼
[Step 5: Write Atomic Temporary File (file.qenc_tmp)]
         │
         ▼
[Step 6: DoD 5220.22-M Shred Original File (0x00 -> 0xFF -> Noise -> Unlink)]
         │
         ▼
[Step 7: Atomic Rename (file.qenc_tmp -> file.qenc)]
         │
         ▼
[Step 8: Export Key & Metrics to file_quantum_key.txt]
```

### Phase 1: Input Target Validation
1. Caller calls `encrypt_file(file_path, shred_original=True, use_bb84=True)`.
2. Validates that `file_path` exists on disk. If not, raises `FileNotFoundError`.

### Phase 2: Quantum Entropy & Key Generation
Depending on the user's selected mode (`use_bb84=True` or `False`):
- **Mode A: BB84 Quantum Key Distribution Protocol (`use_bb84=True`)**:
  1. **Alice State Preparation**: Generates 512 raw random bits and 512 random measurement bases ($0 = +$ rectilinear, $1 = \times$ diagonal) using Hadamard superposition circuits.
  2. **Quantum Transmission**: Simulates photon polarization over an optical channel:
     - Rectilinear ($+$): $0 \to |0\rangle$, $1 \to |1\rangle$
     - Diagonal ($\times$): $0 \to |+\rangle$, $1 \to |-\rangle$
  3. **Bob Measurement**: Bob samples 512 independent random measurement bases. Where bases match, Bob observes Alice's bit with 100% fidelity. Where bases mismatch, quantum collapse causes 50% random uncertainty.
  4. **Basis Sifting**: Alice and Bob communicate public basis choices (not bit values). Matching basis positions are retained (~50% retention $\approx 256$ bits).
  5. **QBER Eavesdropping Detection**: A sacrificial 20% sample is compared. If error rate $\ge 11\%$, eavesdropping is flagged.
  6. **Key Packing**: Remaining bits are packed into bytes. If fewer than 32 bytes remain, SHA-256 stretches them into an exact 32-byte (256-bit) symmetric key.
- **Mode B: Hadamard QRNG Superposition (`use_bb84=False`)**:
  - Initializes a 16-qubit Qiskit `QuantumCircuit`.
  - Applies Hadamard gates $H$ to all 16 qubits: $|\psi\rangle = \frac{1}{\sqrt{2}}(|0\rangle + |1\rangle)^{\otimes 16}$.
  - Samples statevector memory to obtain 256 non-deterministic random bits (32 bytes).

### Phase 3: Quantum Nonce (IV) Generation
- To ensure Galois/Counter Mode (GCM) semantic security, a nonce must **never** be repeated with the same key.
- The engine generates an independent 96-bit (12-byte) quantum random nonce:
  ```python
  nonce_bytes, _ = self.q_engine.generate_quantum_bits(num_bits=96)
  nonce_bytes = nonce_bytes[:12]
  ```
- 96 bits (12 bytes) is the canonical NIST standard for AES-GCM; it avoids the GHASH computational overhead required for non-96-bit IVs.

### Phase 4: AES-256-GCM AEAD Encryption
1. The plaintext file is read in binary mode: `plaintext = f.read()`.
2. An `AESGCM` instance is created with the 32-byte quantum key: `aesgcm = AESGCM(key_bytes)`.
3. The payload is encrypted:
   ```python
   ciphertext_and_tag = aesgcm.encrypt(nonce_bytes, plaintext, None)
   ```
4. Output contains:
   - Encrypted Ciphertext: Exactly $N$ bytes (where $N = \text{len(plaintext)}$).
   - GHASH Authentication Tag: Exactly 16 bytes appended to the ciphertext.

### Phase 5: Atomic Staging & `.qenc` Container Assembly
To prevent data corruption if system power is interrupted mid-write:
1. Data is written to a temporary staging file: `temp_enc_path = file_path + ".qenc_tmp"`.
2. Binary stream written:
   - Magic Header (6 Bytes): `b"QENCv1"`
   - Quantum Nonce (12 Bytes): `nonce_bytes`
   - Ciphertext + Tag ($N + 16$ Bytes): `ciphertext_and_tag`
3. Flushed and closed.

### Phase 6: DoD 5220.22-M 3-Pass Secure Overwrite Shredding
If `shred_original=True`:
1. `SecureShredder.shred_and_delete(file_path)` opens the original file with unbuffered direct binary IO (`buffering=0`).
2. **Pass 1**: Overwrite 100% of the file size with zeroes (`0x00`) $\to$ `flush()` $\to$ `os.fsync()`.
3. **Pass 2**: Overwrite 100% of the file size with ones (`0xFF`) $\to$ `flush()` $\to$ `os.fsync()`.
4. **Pass 3**: Overwrite 100% of the file size with cryptographic pseudo-random noise (`os.urandom`) $\to$ `flush()` $\to$ `os.fsync()`.
5. **Truncation**: Truncates file length to `0` bytes.
6. **Unlink**: Removes the file directory entry (`os.remove()`).
7. **Atomic Rename**: `file_path + ".qenc_tmp"` is atomically renamed to `file_path + ".qenc"`.

### Phase 7: Cryptographic Key Export (`_quantum_key.txt`)
The 32-byte quantum key is Base64 encoded, its SHA-256 fingerprint is calculated, and an export report is written to `<filename>_quantum_key.txt`:
- Creation timestamp (UTC)
- Target and encrypted file names
- SHA-256 key fingerprint
- Quantum engine metrics (qubits, superposition state, QBER %, entropy score)
- Clean Base64 key string (`QUANTUM_KEY_BASE64: ...`)
- User-friendly restoration instructions

---

## 3. End-to-End Decryption Workflow

The decryption workflow verifies file integrity, validates quantum credentials, checks the Galois Field GHASH tag, and restores the original byte-for-byte plaintext.

```
Encrypted File (.qenc)           Quantum Key (.txt or Base64)
         │                                    │
         ▼                                    ▼
[Step 1: Check .qenc Exists]         [Step 2: Ingest & Base64 Decode Key]
         │                                    │
         │                            (Validate Key == 32 Bytes)
         │                                    │
         ▼                                    │
[Step 3: Validate Magic Header "QENCv1"]     │
         │                                    │
         ▼                                    │
[Step 4: Slice 12-Byte Nonce & Ciphertext+Tag]│
         │                                    │
         ▼                                    ▼
[Step 5: AESGCM.decrypt() -> Galois Field GHASH Tag Verification]
         ├── Tag Valid: Decrypt Ciphertext -> Plaintext
         └── Tag Invalid: Throw Cryptographic Exception (Tamper / Bad Key)
         │
         ▼
[Step 6: Resolve Output Path & Write Restored Plaintext]
         │
         ▼
[Step 7: Optional Deletion of .qenc File]
```

### Phase 1: Encrypted File & Key Source Acquisition
1. Caller calls `decrypt_file(enc_file_path, key_b64_or_file, output_file_path=None, delete_encrypted=False)`.
2. Validates that `enc_file_path` exists on disk. If not, raises `FileNotFoundError`.

### Phase 2: Key Ingestion, Extraction & Base64 Decoding
The system accepts either a raw Base64 string or a path to the generated `_quantum_key.txt` file:
1. If `key_b64_or_file` is an existing file path:
   - Reads the file contents.
   - Searches for the token `QUANTUM_KEY_BASE64:`.
   - Extracts the clean Base64 string on the subsequent line.
2. If `key_b64_or_file` is a direct string:
   - Strips leading and trailing whitespace.
3. Decodes Base64 to raw bytes: `key_bytes = base64.b64decode(key_b64)`.
4. **Strict Key Length Check**:
   ```python
   if len(key_bytes) != 32:
       raise ValueError(f"Invalid key length ({len(key_bytes)} bytes). Expected 32 bytes.")
   ```
   If key length is not exactly 256 bits (32 bytes), execution halts immediately.

### Phase 3: Magic Header Validation (`QENCv1`)
1. Opens `enc_file_path` in binary read mode (`"rb"`).
2. Reads the initial 6 bytes:
   ```python
   magic = f.read(len(self.MAGIC_HEADER))  # 6 bytes
   ```
3. Checks `magic == b"QENCv1"`.
   - If header mismatches, raises `ValueError("Invalid file format. Header magic bytes do not match QuantumVault .qenc header.")`.
   - This guards against accidental decryption of arbitrary binary files or corrupt data.

### Phase 4: Binary Stream Slicing (Nonce, Ciphertext, Tag)
1. Reads the next 12 bytes: `nonce_bytes = f.read(12)`.
2. Reads the remaining bytes to EOF: `ciphertext_and_tag = f.read()`.
   - The first $(L - 16)$ bytes are the encrypted ciphertext.
   - The final 16 bytes are the GHASH authentication tag.

### Phase 5: AES-256-GCM AEAD Authentication & Decryption
1. Instantiates `AESGCM` with the verified 32-byte key: `aesgcm = AESGCM(key_bytes)`.
2. Invokes decryption:
   ```python
   try:
       plaintext = aesgcm.decrypt(nonce_bytes, ciphertext_and_tag, None)
   except Exception:
       raise ValueError("Decryption failed! Invalid Quantum Key or corrupted file payload.")
   ```
3. **What happens under the hood during `aesgcm.decrypt`**:
   - The GHASH polynomial is computed over the ciphertext and nonce using the authentication subkey $H = \text{AES}_K(0^{128})$ in the Galois Field $\text{GF}(2^{128})$.
   - The computed tag is compared in constant time with the 16-byte tag stored at the end of `ciphertext_and_tag`.
   - **If the tag matches**: Keystream is generated via AES in Counter (CTR) mode and XORed with the ciphertext, recovering the exact original plaintext bytes.
   - **If even 1 bit of the nonce, ciphertext, or key is modified**: Tag verification fails, and a cryptographic exception is thrown without returning any corrupted plaintext.

### Phase 6: Plaintext Output Path Resolution & Write
1. Resolves destination path:
   - If `output_file_path` is explicitly specified, uses that path.
   - If `enc_file_path` ends with `.qenc`, strips `.qenc` to restore the exact original filename (e.g. `report.pdf.qenc` $\to$ `report.pdf`).
   - Otherwise, appends `.decrypted`.
2. Writes the recovered plaintext bytes to disk:
   ```python
   with open(output_file_path, "wb") as f:
       f.write(plaintext)
   ```

### Phase 7: Optional Secure Cleanup of `.qenc`
If caller specified `delete_encrypted=True`, the `.qenc` container is removed from disk:
```python
if delete_encrypted:
    os.remove(enc_file_path)
```

---

## 4. Binary Container Layout (`.qenc`) & Byte Specifications

The `.qenc` format is a streamlined, cryptographically authenticated binary packaging standard designed for QuantumVault:

```
+------------------------------------------------------------------------------------------------+
|                               QUANTUMVAULT .qenc BINARY CONTAINER                              |
+-------------------+--------------------+------------------------------------+------------------+
|   MAGIC HEADER    |   QUANTUM NONCE    |         ENCRYPTED CIPHERTEXT       |    GHASH TAG     |
|     (6 Bytes)     |     (12 Bytes)     |              (N Bytes)             |    (16 Bytes)    |
+-------------------+--------------------+------------------------------------+------------------+
|  0x51 45 4E 43    |  0x7A 9F 12 C4 ... |  0xD3 4B 89 21 EA 77 10 ...        |  0x1B E4 90 A2...|
|     "QENCv1"      |  96-bit Quantum IV |  AES-CTR Encrypted Plaintext       |  128-bit Auth Tag|
+-------------------+--------------------+------------------------------------+------------------+
▲                   ▲                    ▲                                    ▲                  ▲
Offset 0            Offset 6             Offset 18                            Offset (EOF - 16)  EOF
```

### Detailed Byte Offset Table:

| Field | Offset (Bytes) | Size (Bytes) | Encoding | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| **Magic Header** | `0` to `5` | 6 | ASCII (`QENCv1`) | Container identification and format version validation. |
| **Quantum Nonce** | `6` to `17` | 12 (96 bits) | Binary raw bytes | Unique per-file IV generated from quantum superposition. |
| **Ciphertext** | `18` to `EOF - 16` | $N$ (Plaintext size) | Binary raw bytes | Stream encrypted payload ($P_i \oplus \text{AES}_K(\text{Nonce} \parallel i)$). |
| **GHASH Tag** | `EOF - 16` to `EOF` | 16 (128 bits) | Binary raw bytes | Galois Field $\text{GF}(2^{128})$ authentication tag guaranteeing integrity. |

---

## 5. Key File Specification (`_quantum_key.txt`)

When a file is encrypted, an export credentials file `<basename>_quantum_key.txt` is automatically written alongside it:

```text
================================================================================
QUANTUMVAULT - QUANTUM CRYPTOGRAPHIC KEY EXPORT
================================================================================
Generated Timestamp : 2026-10-27 22:45:00 UTC
Original File Name  : financial_records.xlsx
Encrypted File Path : financial_records.xlsx.qenc
Key Fingerprint     : SHA256:74df27f7b902f61f6e55fffb5f45e6237cfcbd55bb95e67725bc3bd882dcf8f8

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

--------------------------------------------------------------------------------
DECRYPTION INSTRUCTIONS
--------------------------------------------------------------------------------
To decrypt the encrypted file (financial_records.xlsx.qenc):
1. Open QuantumVault Application.
2. Select the .qenc file and specify this key file or paste the QUANTUM_KEY_BASE64 string.
3. Click 'Decrypt File' to restore original contents.
================================================================================
```

### Parsing Logic in `decrypt_file()`:
When the path to this key text file is provided to `decrypt_file()`, the parser searches for:
```python
if "QUANTUM_KEY_BASE64:" in content:
    lines = content.split("QUANTUM_KEY_BASE64:")[1].strip().splitlines()
    key_b64 = lines[0].strip()
```
This isolates the 44-character Base64 key string regardless of comments, timestamps, or headers.

---

## 6. Mathematical & Quantum Foundations

### Hadamard Superposition
Classical pseudo-random number generators (PRNGs) are algorithmic and deterministic. In QuantumVault, bits are sampled from a true quantum superposition state:

$$H = \frac{1}{\sqrt{2}} \begin{pmatrix} 1 & 1 \\ 1 & -1 \end{pmatrix}$$

Applying $H$ to a ground state qubit $|0\rangle$:

$$H|0\rangle = \frac{1}{\sqrt{2}}|0\rangle + \frac{1}{\sqrt{2}}|1\rangle = |+\rangle$$

For $N = 16$ qubits, the multi-qubit tensor state is:

$$|\psi\rangle = |+\rangle^{\otimes 16} = \frac{1}{\sqrt{2^{16}}} \sum_{x=0}^{2^{16}-1} |x\rangle$$

Measuring this wave function collapses it non-deterministically with uniform probability $P(x) = |\frac{1}{\sqrt{65536}}|^2 = \frac{1}{65536}$, yielding maximum Shannon entropy (8.0 bits per byte).

### BB84 QKD Protocol, Sifting & QBER Calculation
1. **Alice States**: Encodes bits $b \in \{0, 1\}$ into photon polarizations across two non-orthogonal bases:
   - Rectilinear Basis ($+$): $|0\rangle$ ($0^\circ$), $|1\rangle$ ($90^\circ$)
   - Diagonal Basis ($\times$): $|+\rangle = \frac{|0\rangle+|1\rangle}{\sqrt{2}}$ ($+45^\circ$), $|-\rangle = \frac{|0\rangle-|1\rangle}{\sqrt{2}}$ ($-45^\circ$)
2. **Bob Measurement**: Selects bases independently at random.
3. **Sifting Ratio**: The probability of Alice and Bob choosing identical bases is:
   $$P(\theta_A = \theta_B) = 0.5$$
   yielding an expected sifting efficiency of ~50%.
4. **Eavesdropper Detection (No-Cloning Theorem & Uncertainty)**:
   - If an eavesdropper (Eve) intercepts a photon, she must choose a basis to measure it.
   - If Eve measures in $+$ when Alice prepared $\times$, she collapses the photon to $|0\rangle$ or $|1\rangle$.
   - When Bob measures in Alice's basis $\times$, Bob gets an erroneous result with probability 50%.
   - Across a 20% sample check, Eve's presence causes a **Quantum Bit Error Rate (QBER)** of ~25%.
   - QuantumVault's security threshold is set to 11.0% (the theoretical threshold where error correction and privacy amplification become impossible):
     $$\text{Channel Status} = \begin{cases} \text{SECURE}, & \text{QBER} < 11.0\% \\ \text{WARNING (High QBER)}, & \text{QBER} \ge 11.0\% \end{cases}$$

### Galois/Counter Mode (GCM) GHASH Authentication Polynomial
AES-GCM combines Counter Mode (CTR) for confidentiality with Galois Field polynomial hashing for authentication:
1. **Hash Key**: $H = \text{AES}_K(0^{128})$.
2. **Galois Field**: Operations occur in $\text{GF}(2^{128})$ modulo the irreducible polynomial:
   $$f(x) = x^{128} + x^7 + x^2 + x + 1$$
3. **GHASH Function**:
   $$S = \sum_{i=1}^{m} C_i \cdot H^{m - i + 1} \pmod{f(x)}$$
4. **Authentication Tag**:
   $$T = \text{MSB}_{128}(S \oplus \text{AES}_K(\text{Nonce} \parallel 1))$$
Because polynomial multiplication over $\text{GF}(2^{128})$ is non-linear and sensitive to every coefficient, modifying even a single bit in $C$ or $\text{Nonce}$ produces an uncorrelated tag with probability $1 - 2^{-128} \approx 1 - 2.9 \times 10^{-39}$.

### DoD 5220.22-M Overwrite Standard
Standard file deletion merely clears filesystem pointer tables (FAT/MFT/inode), leaving data magnetic remanence intact. The National Industrial Security Program Operating Manual (DoD 5220.22-M) specifies:
1. Overwrite all addressable locations with binary zeroes (`0x00`).
2. Overwrite all addressable locations with binary ones (`0xFF`).
3. Overwrite all addressable locations with a pseudo-random sequence (`os.urandom`).
4. Force hardware buffer synchronization via `os.fsync()`.
5. Truncate file pointer to 0 bytes before unlinking.

---

## 7. Security Guarantees & Tamper Resistance

| Threat Vector | Classical Risk | QuantumVault Defense Mechanism | Result |
| :--- | :--- | :--- | :--- |
| **Ciphertext Bit-Flipping** | Attacker flips bits in transit to alter values (e.g. wire transfer). | AES-GCM GHASH authentication tag over $\text{GF}(2^{128})$. | **Decryption instantly aborts**; zero plaintext leaked. |
| **Nonce Reuse Attack** | Using same Nonce twice leaks XOR of plaintexts ($C_1 \oplus C_2$). | Independent 96-bit quantum random nonce sampled per file. | Collision probability $< 2^{-48}$ (negligible). |
| **Forensic Undelete** | Carving tools (PhotoRec, FTK) recover deleted files. | DoD 5220.22-M 3-pass overwrite + `fsync()` + truncate. | Physical sectors overwritten; unrecoverable. |
| **Man-in-the-Middle (Eve)** | Intercepts quantum key channel. | Heisenberg Uncertainty collapses states; QBER jumps to ~25%. | Eavesdropping immediately exposed; channel alerted. |
| **Corrupted Container** | Truncated file or wrong file passed to decryptor. | `QENCv1` 6-byte magic header validation. | Rejected before executing cipher operations. |

---

## 8. Error Handling & Failure Modes Matrix

The following matrix documents the safety checks implemented across [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py):

| Workflow | Condition | Code Location | Exception / Behavior |
| :--- | :--- | :--- | :--- |
| **Encryption** | Target file does not exist | `encrypt_file()` L228-229 | Raises `FileNotFoundError("Source file not found")` |
| **Encryption** | Qiskit library not installed | `QuantumEngine` L68-79 | Seamless fallback to high-entropy `os.urandom` |
| **Encryption** | Sifted key $< 32$ bytes | `simulate_bb84_protocol()` L133-135 | Stretches key deterministically via `hashlib.sha256()` |
| **Decryption** | Target `.qenc` file not found | `decrypt_file()` L340-341 | Raises `FileNotFoundError("Encrypted file not found")` |
| **Decryption** | Key Base64 decoding fails | `decrypt_file()` L358-359 | Raises `ValueError("Failed to decode Quantum Base64 Key")` |
| **Decryption** | Decoded key $\neq 32$ bytes | `decrypt_file()` L356-357 | Raises `ValueError("Invalid key length (... bytes). Expected 32 bytes.")` |
| **Decryption** | Header magic $\neq$ `QENCv1` | `decrypt_file()` L364-365 | Raises `ValueError("Invalid file format. Header magic bytes do not match...")` |
| **Decryption** | Tampered ciphertext / Wrong key | `decrypt_file()` L374-375 | Catches cipher exception $\to$ `ValueError("Decryption failed! Invalid Quantum Key or corrupted file payload.")` |
| **Folder Mode** | Encountering existing `.qenc` | `encrypt_folder()` L407-408 | Automatically skips already encrypted `.qenc` and `_quantum_key.txt` |

---

## 9. Visual Sequence Diagrams

### 1. Encryption Sequence Diagram:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant App as GUI (QuantumVaultApp) / CLI
    participant Cryptor as QuantumFileCryptor
    participant Engine as QuantumEngine (Qiskit 2.x)
    participant Cipher as AESGCM (Cryptography)
    participant Shredder as SecureShredder
    participant Disk as File System

    User->>App: Request Encrypt(file_path, shred=True, bb84=True)
    App->>Cryptor: encrypt_file(file_path, shred_original=True, use_bb84=True)
    
    Cryptor->>Engine: simulate_bb84_protocol(512 bits)
    Note over Engine: Hadamard Gates -> Photons -> Sifting -> QBER
    Engine-->>Cryptor: 256-bit Key (32B) + QKD Metrics
    
    Cryptor->>Engine: generate_quantum_bits(96 bits)
    Engine-->>Cryptor: 96-bit Nonce (12B)
    
    Cryptor->>Disk: Read file_path bytes (Plaintext)
    Disk-->>Cryptor: Plaintext bytes
    
    Cryptor->>Cipher: encrypt(nonce, plaintext, None)
    Note over Cipher: AES-CTR stream cipher + Galois Field GF(2^128) GHASH
    Cipher-->>Cryptor: Ciphertext + 16B Authentication Tag
    
    Cryptor->>Disk: Write temporary file (file.qenc_tmp)
    Note over Cryptor: [b"QENCv1" | Nonce | Ciphertext | Tag]
    
    Cryptor->>Shredder: shred_and_delete(file_path)
    Note over Shredder: Pass 1: 0x00 -> fsync()<br/>Pass 2: 0xFF -> fsync()<br/>Pass 3: PRNG Noise -> fsync()<br/>Truncate(0) -> os.remove()
    Shredder-->>Cryptor: File shred complete
    
    Cryptor->>Disk: Rename file.qenc_tmp -> file.qenc
    Cryptor->>Disk: Write file_quantum_key.txt (Base64 + Metrics)
    Cryptor-->>App: (enc_file_path, key_txt_path, metadata)
    App-->>User: Display Success, Key Fingerprint & Quantum Metrics
```

### 2. Decryption Sequence Diagram:

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant App as GUI (QuantumVaultApp) / CLI
    participant Cryptor as QuantumFileCryptor
    participant Cipher as AESGCM (Cryptography)
    participant Disk as File System

    User->>App: Request Decrypt(file.qenc, key_file_or_b64)
    App->>Cryptor: decrypt_file(enc_path, key_b64_or_file)
    
    Note over Cryptor: Parse key file or string -> base64.b64decode()
    Cryptor->>Cryptor: Validate len(key_bytes) == 32
    
    Cryptor->>Disk: Open file.qenc in "rb" mode
    Cryptor->>Disk: Read first 6 bytes
    Disk-->>Cryptor: Magic bytes
    Cryptor->>Cryptor: Verify magic == b"QENCv1"
    
    Cryptor->>Disk: Read 12-byte Nonce
    Disk-->>Cryptor: nonce_bytes
    
    Cryptor->>Disk: Read remaining bytes (Ciphertext + 16B Tag)
    Disk-->>Cryptor: ciphertext_and_tag
    
    Cryptor->>Cipher: decrypt(nonce_bytes, ciphertext_and_tag, None)
    Note over Cipher: Verify GHASH Tag in GF(2^128)
    
    alt Tag Matches (Data Untampered & Key Correct)
        Cipher-->>Cryptor: Original Plaintext bytes
        Cryptor->>Disk: Write restored file (e.g. file.txt)
        Cryptor-->>App: restored_path
        App-->>User: Decryption Successful! Restored original file.
    else Tag Mismatches or Data Tampered
        Cipher-->>Cryptor: Cryptographic Exception
        Cryptor-->>App: Raise ValueError("Decryption failed! Invalid Key or corrupted payload")
        App-->>User: Show Error Dialog / Reject Operation
    end
```

---

## 10. Code Mapping Reference Table

This table maps every stage of the workflow to the exact code files and functions:

| Operation | Component | File Path | Function / Method | Lines |
| :--- | :--- | :--- | :--- | :--- |
| **Quantum Superposition** | Quantum Engine | [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py) | `QuantumEngine.generate_quantum_bits()` | L37–80 |
| **BB84 QKD Protocol** | Quantum Engine | [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py) | `QuantumEngine.simulate_bb84_protocol()` | L81–149 |
| **DoD File Shredding** | Data Sanitizer | [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py) | `SecureShredder.shred_and_delete()` | L151–202 |
| **Single File Encryption** | Cryptor Engine | [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py) | `QuantumFileCryptor.encrypt_file()` | L215–327 |
| **Single File Decryption** | Cryptor Engine | [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py) | `QuantumFileCryptor.decrypt_file()` | L329–392 |
| **Folder Batch Encryption** | Cryptor Engine | [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py) | `QuantumFileCryptor.encrypt_folder()` | L394–412 |
| **Folder Batch Decryption** | Cryptor Engine | [`quantum_crypto.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_crypto.py) | `QuantumFileCryptor.decrypt_folder()` | L414–431 |
| **CLI Dispatcher** | Command Line | [`quantum_vault.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/quantum_vault.py) | `run_cli()` | L52–110 |
| **GUI Worker Threads** | Desktop GUI | [`gui_app.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/gui_app.py) | `CryptoWorker.run()` | L284–352 |
| **GUI Encrypt Tab** | Desktop GUI | [`gui_app.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/gui_app.py) | `QuantumVaultApp.build_encrypt_tab()` | L476–550 |
| **GUI Decrypt Tab** | Desktop GUI | [`gui_app.py`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/gui_app.py) | `QuantumVaultApp.build_decrypt_tab()` | L554–608 |

---

> 💡 **Related Tools**:
> - Open [`Understanding/index.html`](file:///c:/Users/Samarth%20Kamble/Desktop/Main%20EL/EL3/Quantum-Encryption-EL3/Understanding/index.html) in your browser for an interactive animated visual walkthrough.
> - Run `python Understanding/visual_demo.py` in your terminal for real-time ASCII simulation of both Encryption and Decryption.
