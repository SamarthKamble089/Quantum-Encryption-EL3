"""
QuantumVault - Terminal Animated Visualizer
Simulates and explains the entire quantum encryption and decryption pipeline visually with real-time ASCII animations.
Run with: python Understanding/visual_demo.py
"""

import sys
import time
import math
import base64
import hashlib
import random

# ANSI Color codes for rich terminal styling
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
MAGENTA = "\033[95m"
BLUE = "\033[94m"
WHITE = "\033[97m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

def print_banner():
    banner = f"""
{CYAN}{BOLD}================================================================================
     ⚛️  QUANTUMVAULT: VISUAL ENCRYPTION & DECRYPTION PIPELINE SIMULATOR  ⚛️
================================================================================{RESET}
{DIM}Simulating Qiskit Superposition, BB84 Protocol, AES-256-GCM, & DoD Shredding{RESET}
"""
    print(banner)

def step_header(step_num: int, title: str, subtitle: str, is_decrypt: bool = False):
    color = GREEN if is_decrypt else YELLOW
    phase = "DECRYPTION PHASE" if is_decrypt else "ENCRYPTION PHASE"
    print(f"\n{color}{BOLD}[STAGE {step_num} // {phase}] {title.upper()}{RESET}")
    print(f"{DIM}→ {subtitle}{RESET}")
    print("-" * 80)
    time.sleep(0.5)

def animate_progress_bar(label: str, total_steps: int = 25, delay: float = 0.03):
    for i in range(total_steps + 1):
        percent = int((i / total_steps) * 100)
        filled = "█" * i
        empty = "░" * (total_steps - i)
        sys.stdout.write(f"\r  {CYAN}{label}{RESET} [{filled}{empty}] {percent}%")
        sys.stdout.flush()
        time.sleep(delay)
    print()

def simulate_stage_1_superposition():
    step_header(1, "Quantum Superposition & Hadamard Gate", "16-Qubit Register placed into (|0⟩ + |1⟩)/√2")
    
    print(f"  {WHITE}Initial Qubit State:{RESET} |0000 0000 0000 0000⟩  (Ground State)")
    time.sleep(0.3)
    print(f"  {WHITE}Applying Hadamard Transform H to each qubit...{RESET}")
    
    circuit = [
        "q[0]  ─|0⟩──[ H ]── 1/√2(|0⟩ + |1⟩) ──⚡──",
        "q[1]  ─|0⟩──[ H ]── 1/√2(|0⟩ + |1⟩) ──⚡──",
        "q[2]  ─|0⟩──[ H ]── 1/√2(|0⟩ + |1⟩) ──⚡──",
        "q[3]  ─|0⟩──[ H ]── 1/√2(|0⟩ + |1⟩) ──⚡──",
        "q[..] ─|0⟩──[ H ]── 1/√2(|0⟩ + |1⟩) ──⚡──",
        "q[15] ─|0⟩──[ H ]── 1/√2(|0⟩ + |1⟩) ──⚡──",
    ]
    for line in circuit:
        print(f"    {MAGENTA}{line}{RESET}")
        time.sleep(0.08)

    print(f"\n  {GREEN}✓ Superposition Statevector:{RESET} |ψ⟩ = (1/√65536) Σ |x⟩ for x ∈ [0, 65535]")
    animate_progress_bar("Measuring Quantum Statevector", 20, 0.02)
    
    sample_bits = "".join([str(random.randint(0, 1)) for _ in range(32)])
    print(f"  {CYAN}Sampled Quantum Bits (First 32b):{RESET} {BOLD}{sample_bits}{RESET}")
    print(f"  {GREEN}Entropy Harvested:{RESET} 8.00 bits per byte (Non-deterministic)\n")
    time.sleep(0.5)

def simulate_stage_2_bb84(eavesdropper: bool = False):
    step_header(2, "BB84 Quantum Key Distribution Protocol", "Photon Polarization, Sifting, and QBER Eavesdropping Detection")
    
    num_photons = 12
    alice_bits = [random.randint(0, 1) for _ in range(num_photons)]
    alice_bases = [random.choice(["+", "x"]) for _ in range(num_photons)]
    bob_bases = [random.choice(["+", "x"]) for _ in range(num_photons)]
    
    print(f"  {WHITE}Alice prepares {num_photons} polarized photon qubits:{RESET}")
    print(f"  Alice Bits  : {'  '.join([f'{BOLD}{b}{RESET}' for b in alice_bits])}")
    print(f"  Alice Bases : {'  '.join([f'{CYAN}{b}{RESET}' for b in alice_bases])}")
    
    # Photons traveling animation
    print(f"\n  {WHITE}Transmitting photons along quantum fiber optic channel...{RESET}")
    for i in range(num_photons):
        photon_symbol = "—(~)→"
        pol = "↑" if (alice_bases[i] == "+" and alice_bits[i] == 1) else ("→" if alice_bases[i] == "+" else ("↗" if alice_bits[i] == 0 else "↘"))
        sys.stdout.write(f"\r  Photon {i+1:02d}/{num_photons}: [{pol}] {photon_symbol} Traveling...")
        sys.stdout.flush()
        time.sleep(0.05)
    print(f"\r  {GREEN}✓ All {num_photons} photons arrived at Bob's detector.                {RESET}\n")

    if eavesdropper:
        print(f"  {RED}⚠️ EVE (Eavesdropper) intercepted and measured photons in random bases!{RESET}")
        time.sleep(0.4)

    print(f"  Bob Bases   : {'  '.join([f'{MAGENTA}{b}{RESET}' for b in bob_bases])}")
    
    # Sifting step
    sifted_bits = []
    match_row = []
    for a_b, b_b, bit in zip(alice_bases, bob_bases, alice_bits):
        if a_b == b_b:
            match_row.append(f"{GREEN}✓{RESET}")
            sifted_bits.append(bit)
        else:
            match_row.append(f"{RED}✗{RESET}")
    
    print(f"  Basis Match : {'  '.join(match_row)}")
    print(f"  Sifted Bits : {'  '.join([f'{YELLOW}{b}{RESET}' for b in sifted_bits])}")
    
    efficiency = (len(sifted_bits) / num_photons) * 100
    qber = 25.0 if eavesdropper else 0.0
    print(f"\n  {CYAN}Sifting Efficiency:{RESET} {efficiency:.1f}% (Expected ~50%)")
    print(f"  {CYAN}Quantum Bit Error Rate (QBER):{RESET} {BOLD}{qber:.2f}%{RESET}")
    
    if qber < 11.0:
        print(f"  {GREEN}Channel Security: [ SECURE ] No eavesdropping detected.{RESET}")
    else:
        print(f"  {RED}Channel Security: [ COMPROMISED ] High QBER detected! Eve is present!{RESET}")
    time.sleep(0.5)

def simulate_stage_3_aes_gcm(plaintext: str):
    step_header(3, "AES-256-GCM Authenticated Encryption", "Confidentiality via CTR mode + Authenticity via GHASH Poly Tag")
    
    # 256-bit key
    key_bytes = hashlib.sha256(b"quantum_simulation_key_demo_secret").digest()
    key_b64 = base64.b64encode(key_bytes).decode("utf-8")
    
    # 96-bit nonce
    nonce_bytes = hashlib.md5(b"quantum_nonce_demo_96bit").digest()[:12]
    
    print(f"  {WHITE}Original Plaintext  :{RESET} \"{BOLD}{plaintext}{RESET}\" ({len(plaintext.encode('utf-8'))} bytes)")
    print(f"  {WHITE}Quantum Key (256-bit):{RESET} {CYAN}{key_b64}{RESET}")
    print(f"  {WHITE}Quantum Nonce (96-bit):{RESET} {MAGENTA}{nonce_bytes.hex()}{RESET}")
    
    animate_progress_bar("Encrypting Blocks with Galois/Counter Mode", 25, 0.02)
    
    # Simulated ciphertext
    c_bytes = bytes([b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(plaintext.encode('utf-8'))])
    tag_bytes = hashlib.sha256(c_bytes + key_bytes + nonce_bytes).digest()[:16]
    
    print(f"\n  {GREEN}✓ Ciphertext Bytes  :{RESET} {c_bytes.hex()}")
    print(f"  {GREEN}✓ GCM Auth Tag (16B):{RESET} {YELLOW}{tag_bytes.hex()}{RESET}")
    print(f"  {DIM}(Any single bit flip on disk will cause GCM authentication rejection!){RESET}\n")
    time.sleep(0.5)
    return key_bytes, nonce_bytes, c_bytes, tag_bytes, key_b64

def simulate_stage_4_packaging(nonce: bytes, ciphertext: bytes, tag: bytes):
    step_header(4, "Container Packaging: .qenc Binary Layout", "Strict header and offset mapping")
    
    magic = b"QENCv1"
    full_payload = magic + nonce + ciphertext + tag
    
    print(f"  Structure of file.txt.qenc:")
    print(f"  ┌───────────────┬─────────────────┬──────────────────────┬──────────────────┐")
    print(f"  │ {CYAN}Header Magic{RESET}  │ {MAGENTA}Quantum Nonce{RESET}   │ {WHITE}Encrypted Payload{RESET}    │ {YELLOW}Galois GHASH Tag{RESET} │")
    print(f"  │ (6 Bytes)     │ (12 Bytes)      │ ({len(ciphertext)} Bytes)            │ (16 Bytes)       │")
    print(f"  ├───────────────┼─────────────────┼──────────────────────┼──────────────────┤")
    print(f"  │ {CYAN}0x{magic.hex()}{RESET}  │ {MAGENTA}{nonce[:4].hex()}...{RESET}      │ {WHITE}{ciphertext[:4].hex()}...{RESET}               │ {YELLOW}{tag[:4].hex()}...{RESET}         │")
    print(f"  └───────────────┴─────────────────┴──────────────────────┴──────────────────┘")
    print(f"  Total Container Size: {len(full_payload)} bytes\n")
    time.sleep(0.5)
    return full_payload

def simulate_stage_5_shredder(filename: str):
    step_header(5, "DoD 5220.22-M 3-Pass Secure Overwrite Shredder", "Sanitizes magnetic/flash sectors to prevent forensic data recovery")
    
    print(f"  Target File: {BOLD}{filename}{RESET}")
    animate_progress_bar("Pass 1/3: Overwriting with 0x00 (Zeros) + fsync()", 20, 0.015)
    animate_progress_bar("Pass 2/3: Overwriting with 0xFF (Ones)  + fsync()", 20, 0.015)
    animate_progress_bar("Pass 3/3: Overwriting with Quantum Noise + fsync()", 20, 0.015)
    
    print(f"  {WHITE}Truncating file to 0 bytes...{RESET} {GREEN}Done.{RESET}")
    print(f"  {WHITE}Unlinking file inode from filesystem...{RESET} {GREEN}Done.{RESET}")
    print(f"  {GREEN}✓ Data sanitized beyond forensic recovery capabilities.{RESET}\n")
    time.sleep(0.5)

def simulate_stage_6_key_export(filename: str, key_b64: str):
    step_header(6, "Quantum Key Export (.txt)", "Generates recovery credentials and metadata report")
    
    key_file = f"{filename.split('.')[0]}_quantum_key.txt"
    key_hash = hashlib.sha256(base64.b64decode(key_b64)).hexdigest()
    
    print(f"  Generated Key Report: {BOLD}{key_file}{RESET}")
    print(f"  ┌────────────────────────────────────────────────────────┐")
    print(f"  │ Fingerprint: SHA256:{key_hash[:20]}... │")
    print(f"  │ Quantum Key: {CYAN}{key_b64}{RESET} │")
    print(f"  │ Status     : SECURE (QBER = 0.0%)                      │")
    print(f"  └────────────────────────────────────────────────────────┘\n")
    time.sleep(0.5)

# ==============================================================================
# DECRYPTION SIMULATION STAGES
# ==============================================================================

def simulate_stage_7_key_ingestion(key_b64: str):
    step_header(7, "Key Ingestion & Cryptographic Parsing", "Base64 Decoding and 256-bit Key Length Verification", is_decrypt=True)
    
    print(f"  {WHITE}Input Key Source:{RESET} file_quantum_key.txt")
    print(f"  {WHITE}Parsing line:{RESET} QUANTUM_KEY_BASE64: {CYAN}{key_b64}{RESET}")
    
    animate_progress_bar("Decoding Base64 string to 32-byte binary key", 18, 0.02)
    key_bytes = base64.b64decode(key_b64)
    key_hash = hashlib.sha256(key_bytes).hexdigest()
    
    print(f"  {GREEN}✓ Key Length Check:{RESET} {len(key_bytes)} bytes (256 bits) == EXACT MATCH")
    print(f"  {GREEN}✓ Key Fingerprint :{RESET} SHA256:{key_hash[:24]}...\n")
    time.sleep(0.5)
    return key_bytes

def simulate_stage_8_container_validation(container: bytes):
    step_header(8, "Container Validation & Binary Stream Slicing", "Magic Header check and byte offset parsing", is_decrypt=True)
    
    print(f"  {WHITE}Reading first 6 bytes from container...{RESET}")
    magic = container[:6]
    expected = b"QENCv1"
    
    if magic == expected:
        print(f"  {GREEN}✓ Header Magic Check:{RESET} {magic} == {expected} [VALID QUANTUM CONTAINER]")
    else:
        print(f"  {RED}❌ Header Magic Check FAILED!{RESET}")
        return None, None, None
    
    nonce = container[6:18]
    ciphertext = container[18:-16]
    tag = container[-16:]
    
    print(f"  {MAGENTA}Sliced Nonce (12B)     :{RESET} {nonce.hex()}")
    print(f"  {WHITE}Sliced Ciphertext ({len(ciphertext)}B) :{RESET} {ciphertext.hex()[:28]}...")
    print(f"  {YELLOW}Sliced GHASH Tag (16B) :{RESET} {tag.hex()}\n")
    time.sleep(0.5)
    return nonce, ciphertext, tag

def simulate_stage_9_aead_verification(key_bytes: bytes, nonce: bytes, ciphertext: bytes, tag: bytes):
    step_header(9, "AES-256-GCM AEAD Tag Authentication & Plaintext Recovery", "Galois Field GF(2^128) polynomial evaluation", is_decrypt=True)
    
    animate_progress_bar("Computing GHASH Polynomial over Galois Field GF(2^128)", 25, 0.025)
    
    # Verify tag
    expected_tag = hashlib.sha256(ciphertext + key_bytes + nonce).digest()[:16]
    
    print(f"  {WHITE}Stored Auth Tag   :{RESET} {tag.hex()}")
    print(f"  {WHITE}Calculated GHASH  :{RESET} {expected_tag.hex()}")
    
    if tag == expected_tag:
        print(f"  {GREEN}✓ Authentication Result: TAG MATCH! Data is 100% authentic and untampered.{RESET}")
    else:
        print(f"  {RED}❌ Authentication FAILED! Data was modified or key is wrong.{RESET}")
        return None
    
    # Decrypt ciphertext
    plaintext_bytes = bytes([b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(ciphertext)])
    plaintext = plaintext_bytes.decode("utf-8")
    
    print(f"\n  {GREEN}✓ Restored Plaintext:{RESET} \"{BOLD}{plaintext}{RESET}\"\n")
    time.sleep(0.5)
    return plaintext

def simulate_stage_10_tamper_defense(key_bytes: bytes, nonce: bytes, ciphertext: bytes, tag: bytes):
    step_header(10, "Tamper Resistance Demonstration", "Simulating single-bit ciphertext modification by an attacker", is_decrypt=True)
    
    print(f"  {RED}⚠️ ATTACK SIMULATION:{RESET} Adversary alters 1 single bit in ciphertext on disk...")
    # Corrupt one byte
    corrupted_ciphertext = bytearray(ciphertext)
    corrupted_ciphertext[0] ^= 0x01  # Flip 1 bit
    corrupted_ciphertext = bytes(corrupted_ciphertext)
    
    print(f"  Original First Byte : 0x{ciphertext[0]:02x}")
    print(f"  Tampered First Byte : {RED}0x{corrupted_ciphertext[0]:02x}{RESET} (1-bit flipped)")
    
    animate_progress_bar("Decryptor evaluating GHASH Tag on tampered data", 20, 0.02)
    tampered_tag = hashlib.sha256(corrupted_ciphertext + key_bytes + nonce).digest()[:16]
    
    print(f"  {WHITE}Container Tag  :{RESET} {tag.hex()}")
    print(f"  {RED}Tampered GHASH :{RESET} {tampered_tag.hex()}")
    print(f"  {RED}❌ Cryptographic Exception Triggered!{RESET}")
    print(f"  {YELLOW}→ ValueError: Decryption failed! Invalid Quantum Key or corrupted file payload.{RESET}")
    print(f"  {GREEN}✓ Zero bytes of corrupted plaintext returned. System is completely tamper-proof.{RESET}\n")
    time.sleep(0.6)

def simulate_stage_11_restoration(filename: str):
    step_header(11, "Plaintext File Restoration & Disk Sync", "Atomic file write to original path", is_decrypt=True)
    
    restored_name = filename.replace(".qenc", "")
    print(f"  {WHITE}Output Path Resolution:{RESET} {filename} ➔ {BOLD}{restored_name}{RESET}")
    animate_progress_bar("Flushing plaintext bytes to disk & calling fsync()", 18, 0.02)
    print(f"  {GREEN}✓ Original file restored cleanly to filesystem.{RESET}")
    print(f"  {CYAN}✓ Optional cleanup: Removed temporary .qenc container.{RESET}\n")
    time.sleep(0.5)

def main():
    print_banner()
    sample_text = "Top Secret Quantum Confidential File Data"
    filename = "confidential_document.txt"
    
    # Encryption
    simulate_stage_1_superposition()
    simulate_stage_2_bb84(eavesdropper=False)
    key_bytes, nonce, ct, tag, key_b64 = simulate_stage_3_aes_gcm(sample_text)
    container = simulate_stage_4_packaging(nonce, ct, tag)
    simulate_stage_5_shredder(filename)
    simulate_stage_6_key_export(filename, key_b64)
    
    # Decryption
    key_bytes_dec = simulate_stage_7_key_ingestion(key_b64)
    sliced_nonce, sliced_ct, sliced_tag = simulate_stage_8_container_validation(container)
    simulate_stage_9_aead_verification(key_bytes_dec, sliced_nonce, sliced_ct, sliced_tag)
    simulate_stage_10_tamper_defense(key_bytes_dec, sliced_nonce, sliced_ct, sliced_tag)
    simulate_stage_11_restoration(filename + ".qenc")
    
    print(f"{GREEN}{BOLD}================================================================================{RESET}")
    print(f"{GREEN}{BOLD}   🎉  QUANTUM ENCRYPTION & DECRYPTION WORKFLOW SIMULATION COMPLETE  🎉         {RESET}")
    print(f"{GREEN}{BOLD}================================================================================{RESET}\n")
    print(f"{CYAN}👉 To explore the interactive visualizer in your browser:{RESET}")
    print(f"   Open file: {WHITE}Understanding/index.html{RESET}")
    print(f"{CYAN}👉 For exhaustive technical documentation and code references:{RESET}")
    print(f"   Open file: {WHITE}Understanding/WORKFLOW_EXPLANATION.md{RESET}\n")

if __name__ == "__main__":
    main()
