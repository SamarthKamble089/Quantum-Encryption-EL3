"""
QuantumVault - Main Entry Point
Supports both PyQt6 Desktop GUI mode and Headless CLI mode.

Usage:
  GUI Mode:
    python quantum_vault.py

  CLI Mode:
    python quantum_vault.py --encrypt myfile.txt
    python quantum_vault.py --encrypt myfile.txt --no-shred
    python quantum_vault.py --decrypt myfile.txt.qenc --key myfile_quantum_key.txt
"""

import os
import sys
import argparse
from typing import Optional

# Ensure utf-8 output on Windows consoles
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

from quantum_crypto import QuantumFileCryptor, SecureShredder

def main():
    parser = argparse.ArgumentParser(
        description="QuantumVault - Quantum Cryptographic File Encryption & Erasure System (Superposition-Powered)"
    )
    parser.add_argument("--cli", action="store_true", help="Force CLI mode instead of launching PyQt6 GUI")
    parser.add_argument("-e", "--encrypt", type=str, help="Path to file or directory to encrypt")
    parser.add_argument("-d", "--decrypt", type=str, help="Path to .qenc file or directory to decrypt")
    parser.add_argument("-k", "--key", type=str, help="Path to _quantum_key.txt file or Base64 key string")
    parser.add_argument("--no-shred", action="store_true", help="Do not secure-shred original file after encryption")
    parser.add_argument("--delete-qenc", action="store_true", help="Delete .qenc file after successful decryption")
    parser.add_argument("--dir", type=str, help="Initial working directory for GUI workspace tree")

    args = parser.parse_args()

    # If encrypt/decrypt CLI arguments are passed or --cli flag is set, run CLI mode
    if args.encrypt or args.decrypt or args.cli:
        run_cli(args)
    else:
        # Launch PyQt6 GUI
        try:
            from gui_app import launch_gui
            print("[QuantumVault] Launching PyQt6 GUI...")
            launch_gui(root_dir=args.dir or os.getcwd())
        except Exception as e:
            print(f"[QuantumVault Error] Could not launch GUI: {e}")
            print("[QuantumVault] Falling back to CLI mode...")
            parser.print_help()


def run_cli(args):
    cryptor = QuantumFileCryptor()
    
    if args.encrypt:
        target = args.encrypt
        shred = not args.no_shred

        if not os.path.exists(target):
            print(f"❌ Error: Target file or folder does not exist: {target}")
            sys.exit(1)

        print(f"==================================================")
        print(f"  QUANTUMVAULT - QUANTUM ENCRYPTION CLI")
        print(f"==================================================")
        print(f"Target Path    : {target}")
        print(f"Secure Shred   : {shred} (DoD 5220.22-M 3-Pass Overwrite)")
        print(f"Quantum Mode   : Quantum Superposition Engine (Hadamard H|0>)")
        print(f"--------------------------------------------------")

        if os.path.isdir(target):
            results = cryptor.encrypt_folder(target, shred_original=shred)
            print(f"✅ Successfully encrypted {len(results)} files in folder.")
        else:
            enc_path, key_path, meta = cryptor.encrypt_file(target, shred_original=shred)
            print(f"✅ File Encrypted Successfully!")
            print(f"🔒 Encrypted File : {enc_path}")
            print(f"🔑 Quantum Key TXT: {key_path}")
            print(f"🛡️ Key Fingerprint: SHA256:{meta['key_hash']}")

    elif args.decrypt:
        target = args.decrypt
        key_input = args.key

        if not os.path.exists(target):
            print(f"❌ Error: Encrypted file does not exist: {target}")
            sys.exit(1)

        if not key_input:
            print("❌ Error: Missing --key parameter. Please specify path to key TXT file or Base64 key.")
            sys.exit(1)

        print(f"==================================================")
        print(f"  QUANTUMVAULT - QUANTUM DECRYPTION CLI")
        print(f"==================================================")
        print(f"Encrypted File : {target}")
        print(f"Key Source     : {key_input}")
        print(f"--------------------------------------------------")

        if os.path.isdir(target):
            results = cryptor.decrypt_folder(target, key_input, delete_encrypted=args.delete_qenc)
            print(f"✅ Successfully decrypted {len(results)} files in folder.")
        else:
            dec_path = cryptor.decrypt_file(target, key_input, delete_encrypted=args.delete_qenc)
            print(f"🔓 Decryption Successful!")
            print(f"✨ Restored File: {dec_path}")
    else:
        print("Please provide --encrypt <path> or --decrypt <path> --key <key_file>")


if __name__ == "__main__":
    main()
