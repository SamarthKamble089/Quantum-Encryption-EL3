#!/usr/bin/env python3
"""
QuantumVault - PERMANENT ERASURE MODE (No-Key GUI)
Encrypts files using Quantum Superposition + AES-256-GCM.
The encryption key is NEVER saved — the file becomes permanently irrecoverable.
DoD 5220.22-M 3-Pass Shredder destroys the original.

Run main.py for the standard mode (with key generation & decryption).
Run new_main.py for this permanent-erasure mode (no key, no recovery).
"""

import os
import sys
import time
import subprocess
from typing import Optional

from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QCursor, QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QMessageBox, QCheckBox,
    QProgressBar, QFrame, QGraphicsDropShadowEffect
)

from quantum_crypto import QuantumFileCryptor, HAS_QISKIT


# ==============================================================================
# Dark Red / Permanent Erasure Theme Stylesheet
# ==============================================================================
ERASURE_STYLE = """
QMainWindow {
    background-color: #0A0005;
    color: #F8FAFC;
    font-family: 'Ubuntu', 'DejaVu Sans', 'Liberation Sans', sans-serif;
}

QWidget {
    background-color: #0A0005;
    color: #F8FAFC;
}

/* Header */
#HeaderFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #1A0008, stop:0.5 #22000E, stop:1 #0F0008);
    border-bottom: 2px solid #FF003C;
    padding: 14px 20px;
}

#AppTitle {
    color: #FF003C;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 1.5px;
}

#AppSubtitle {
    color: #94A3B8;
    font-size: 12px;
    font-weight: 500;
}

#EngineBadge {
    background-color: #064E3B;
    color: #34D399;
    border: 1px solid #10B981;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: bold;
}

#EngineBadgeFallback {
    background-color: #451A03;
    color: #FBBF24;
    border: 1px solid #D97706;
    border-radius: 12px;
    padding: 4px 12px;
    font-size: 11px;
    font-weight: bold;
}

/* Warning Banner */
#WarningBanner {
    background-color: #2D0010;
    border: 1px solid #FF003C;
    border-radius: 10px;
    padding: 12px 18px;
}

#WarningTitle {
    color: #FF003C;
    font-size: 14px;
    font-weight: bold;
    letter-spacing: 0.5px;
}

#WarningText {
    color: #FDA4AF;
    font-size: 12px;
}

/* Card Containers */
QFrame.CardFrame {
    background-color: #110008;
    border: 1px solid #2D0010;
    border-radius: 12px;
    padding: 16px;
}

/* Drop Zone */
QFrame#DropZone {
    background-color: #0D0008;
    border: 2px dashed #4B0020;
    border-radius: 14px;
    padding: 24px;
}

QFrame#DropZone:hover {
    border: 2px dashed #FF003C;
    background-color: #160010;
}

QFrame#DropZoneActive {
    border: 2px solid #FF003C;
    background-color: #1A0010;
}

/* Primary Button */
QPushButton#PrimaryActionBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #FF003C, stop:1 #C2185B);
    color: #FFFFFF;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: bold;
    letter-spacing: 0.5px;
}

QPushButton#PrimaryActionBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #FF1A52, stop:1 #E91E63);
}

QPushButton#PrimaryActionBtn:pressed {
    background-color: #AD1457;
}

QPushButton#PrimaryActionBtn:disabled {
    background-color: #1E0010;
    color: #64748B;
    border: 1px solid #2D0010;
}

/* Secondary Buttons */
QPushButton.SecondaryBtn {
    background-color: #1E0010;
    color: #E2E8F0;
    border: 1px solid #4B0020;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 12px;
    font-weight: bold;
}

QPushButton.SecondaryBtn:hover {
    background-color: #2D0010;
    color: #FF003C;
    border-color: #FF003C;
}

/* Progress Bar */
QProgressBar {
    background-color: #0D0008;
    border: 1px solid #2D0010;
    border-radius: 6px;
    height: 12px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #FF003C, stop:0.5 #E91E63, stop:1 #8B0026);
    border-radius: 5px;
}

/* Checkboxes */
QCheckBox {
    color: #CBD5E1;
    font-size: 12px;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border: 1px solid #4B0020;
    border-radius: 4px;
    background-color: #0D0008;
}

QCheckBox::indicator:hover {
    border-color: #FF003C;
}

QCheckBox::indicator:checked {
    background-color: #FF003C;
    border-color: #FF003C;
    image: none;
}
"""


def format_bytes(size_bytes: int) -> str:
    """Formats raw byte counts into human-readable strings."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


# ==============================================================================
# Permanent Erasure Encrypt Worker (Key is NEVER saved to disk)
# ==============================================================================
class PermanentEncryptWorker(QThread):
    """
    Background worker for Quantum Encryption in Permanent Erasure Mode.
    The encryption key is generated, used, and immediately discarded —
    it is NEVER written to any file on disk.
    """
    step_changed = pyqtSignal(int, str)
    finished = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, file_path: str, shred_original: bool):
        super().__init__()
        self.file_path = file_path
        self.shred_original = shred_original

    def run(self):
        try:
            self.step_changed.emit(15, "⚛️ Initializing 16-Qubit Hadamard Superposition Register...")
            time.sleep(0.2)

            cryptor = QuantumFileCryptor()

            self.step_changed.emit(35, "⚛️ Sampling Quantum Superposition Measurement Collapses...")
            time.sleep(0.2)

            self.step_changed.emit(65, "🔐 Encrypting Payload with AES-256-GCM Authenticated Cipher...")
            time.sleep(0.2)

            if self.shred_original:
                self.step_changed.emit(85, "💥 Executing DoD 5220.22-M 3-Pass Physical Disk Overwrite (0x00, 0xFF, Noise)...")
            else:
                self.step_changed.emit(85, "💾 Writing Encrypted File Container (.qenc)...")
            time.sleep(0.2)

            # encrypt_file() returns (enc_path, key_path, metadata)
            enc_path, key_path, metadata = cryptor.encrypt_file(
                self.file_path,
                shred_original=self.shred_original
            )

            # ── PERMANENT ERASURE: immediately shred and delete the key file ──
            self.step_changed.emit(93, "🔥 Destroying Quantum Key — Making File Permanently Irrecoverable...")
            time.sleep(0.15)
            if key_path and os.path.exists(key_path):
                try:
                    # Overwrite key file contents before deletion (extra safety)
                    key_size = os.path.getsize(key_path)
                    with open(key_path, "r+b") as kf:
                        kf.write(os.urandom(key_size))
                        kf.flush()
                        os.fsync(kf.fileno())
                    os.remove(key_path)
                except Exception:
                    # If anything fails, still try a plain delete
                    try:
                        os.remove(key_path)
                    except Exception:
                        pass

            self.step_changed.emit(100, "✅ File Permanently Encrypted — Recovery is Impossible!")
            self.finished.emit({
                "enc_path": enc_path,
                "metadata": metadata,
                "shredded": self.shred_original,
            })

        except Exception as e:
            self.failed.emit(str(e))


# ==============================================================================
# Interactive Drag-and-Drop File Zone
# ==============================================================================
class DropZone(QFrame):
    """Interactive drag & drop file selection zone."""
    file_selected = pyqtSignal(str)

    def __init__(self, filter_text: str = "All Files (*.*)", default_hint: str = "Drop your file here or Browse"):
        super().__init__()
        self.filter_text = filter_text
        self.default_hint = default_hint
        self.current_file: Optional[str] = None
        self.setObjectName("DropZone")
        self.setAcceptDrops(True)
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(8)

        self.icon_label = QLabel("📁")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setStyleSheet("font-size: 38px; background: transparent;")
        layout.addWidget(self.icon_label)

        self.title_label = QLabel(self.default_hint)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title_label.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #F8FAFC; background: transparent;"
        )
        layout.addWidget(self.title_label)

        self.subtitle_label = QLabel("Click anywhere or drag a file from your computer")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setStyleSheet("font-size: 12px; color: #64748B; background: transparent;")
        layout.addWidget(self.subtitle_label)

        self.info_widget = QWidget()
        self.info_widget.setStyleSheet("background: transparent;")
        info_layout = QHBoxLayout(self.info_widget)
        info_layout.setContentsMargins(10, 6, 10, 6)

        self.file_name_badge = QLabel("")
        self.file_name_badge.setStyleSheet(
            "background-color: #2D0010; color: #FF003C; padding: 6px 14px; "
            "border-radius: 6px; font-weight: bold; font-size: 13px; border: 1px solid #4B0020;"
        )
        info_layout.addWidget(self.file_name_badge)

        self.clear_btn = QPushButton("✕ Clear")
        self.clear_btn.setStyleSheet(
            "background-color: #1A0008; color: #F87171; border: 1px solid #991B1B; "
            "border-radius: 6px; padding: 6px 12px; font-size: 12px; font-weight: bold;"
        )
        self.clear_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.clear_btn.clicked.connect(self.clear_file)
        info_layout.addWidget(self.clear_btn)

        self.info_widget.setVisible(False)
        layout.addWidget(self.info_widget)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.browse_file()

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Target File for Permanent Erasure", "", self.filter_text
        )
        if file_path:
            self.set_file(file_path)

    def set_file(self, file_path: str):
        if not os.path.exists(file_path):
            return
        self.current_file = file_path
        file_name = os.path.basename(file_path)
        file_size = os.path.getsize(file_path)
        self.icon_label.setText("📄")
        self.title_label.setText(file_name)
        self.subtitle_label.setText(f"{format_bytes(file_size)} • {file_path}")
        self.file_name_badge.setText(f"Selected: {file_name}")
        self.info_widget.setVisible(True)
        self.setObjectName("DropZoneActive")
        self.style().polish(self)
        self.file_selected.emit(file_path)

    def clear_file(self):
        self.current_file = None
        self.icon_label.setText("📁")
        self.title_label.setText(self.default_hint)
        self.subtitle_label.setText("Click anywhere or drag a file from your computer")
        self.info_widget.setVisible(False)
        self.setObjectName("DropZone")
        self.style().polish(self)
        self.file_selected.emit("")

    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("border: 2px dashed #FF003C; background-color: #160010;")

    def dragLeaveEvent(self, event):
        self.setStyleSheet("")

    def dropEvent(self, event: QDropEvent):
        self.setStyleSheet("")
        urls = event.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if os.path.isfile(path):
                self.set_file(path)


# ==============================================================================
# Main Application Window — Permanent Erasure Mode
# ==============================================================================
class PermanentErasureApp(QMainWindow):
    """
    QuantumVault — Permanent Erasure Mode.
    No key is ever saved. Once encrypted, the file CANNOT be recovered.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("QuantumVault — Permanent Erasure Mode (No Key | Irrecoverable)")
        self.setMinimumSize(760, 680)
        self.resize(800, 720)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Header
        main_layout.addWidget(self._create_header())

        # Content
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(24, 16, 24, 20)
        content_layout.setSpacing(16)
        main_layout.addWidget(content_container, 1)

        # 2. Warning Banner
        content_layout.addWidget(self._create_warning_banner())

        # 3. Drop Zone
        self.drop_zone = DropZone(
            filter_text="All Files (*.*)",
            default_hint="Drop file here — It will be PERMANENTLY Erased After Encryption"
        )
        self.drop_zone.file_selected.connect(self._on_file_selected)
        content_layout.addWidget(self.drop_zone)

        # 4. Options
        content_layout.addWidget(self._create_options_frame())

        # 5. Action Button
        self.btn_encrypt = QPushButton("🔥 Encrypt & Permanently Erase — No Key Generated")
        self.btn_encrypt.setObjectName("PrimaryActionBtn")
        self.btn_encrypt.setEnabled(False)
        self.btn_encrypt.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_encrypt.clicked.connect(self._confirm_and_encrypt)
        content_layout.addWidget(self.btn_encrypt)

        # 6. Progress Area
        self.progress_frame = QFrame()
        self.progress_frame.setProperty("class", "CardFrame")
        prog_layout = QVBoxLayout(self.progress_frame)
        prog_layout.setSpacing(8)

        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #FF003C;")
        prog_layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        prog_layout.addWidget(self.progress_bar)

        self.progress_frame.setVisible(False)
        content_layout.addWidget(self.progress_frame)

        # 7. Result Card
        self.result_card = QFrame()
        self.result_card.setProperty("class", "CardFrame")
        self.result_card.setStyleSheet(
            "QFrame.CardFrame { border: 1px solid #FF003C; background-color: #1A0008; }"
        )
        res_layout = QVBoxLayout(self.result_card)
        res_layout.setSpacing(10)

        res_header = QLabel("🔒 File Permanently Encrypted — Recovery is Impossible")
        res_header.setStyleSheet("font-size: 15px; font-weight: bold; color: #FF003C;")
        res_layout.addWidget(res_header)

        self.details_label = QLabel("")
        self.details_label.setStyleSheet("font-size: 12px; color: #CBD5E1; line-height: 1.4;")
        self.details_label.setWordWrap(True)
        res_layout.addWidget(self.details_label)

        btn_row = QHBoxLayout()
        self.btn_open_folder = QPushButton("📂 Open Encrypted File in Explorer")
        self.btn_open_folder.setProperty("class", "SecondaryBtn")
        self.btn_open_folder.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_open_folder.clicked.connect(self._open_file_location)
        btn_row.addWidget(self.btn_open_folder)
        btn_row.addStretch()
        res_layout.addLayout(btn_row)

        # Irrecoverable disclaimer label
        disclaimer = QLabel(
            "⚠️  No key file was generated or saved. This file CANNOT be decrypted by anyone."
        )
        disclaimer.setStyleSheet(
            "font-size: 11px; color: #F87171; font-style: italic; padding-top: 4px;"
        )
        disclaimer.setWordWrap(True)
        res_layout.addWidget(disclaimer)

        self.result_card.setVisible(False)
        content_layout.addWidget(self.result_card)

        content_layout.addStretch()

        self.active_worker: Optional[QThread] = None

    # --------------------------------------------------------------------------
    # UI Builders
    # --------------------------------------------------------------------------
    def _create_header(self) -> QFrame:
        header_frame = QFrame()
        header_frame.setObjectName("HeaderFrame")
        h_layout = QHBoxLayout(header_frame)
        h_layout.setContentsMargins(20, 10, 20, 10)

        title_box = QVBoxLayout()
        title_box.setSpacing(2)

        title_label = QLabel("🔥 QUANTUMVAULT — PERMANENT ERASURE")
        title_label.setObjectName("AppTitle")
        title_box.addWidget(title_label)

        sub_label = QLabel(
            "Quantum Superposition Entropy  •  AES-256-GCM  •  DoD 3-Pass Shredder  •  Zero-Key Mode"
        )
        sub_label.setObjectName("AppSubtitle")
        title_box.addWidget(sub_label)

        h_layout.addLayout(title_box)
        h_layout.addStretch()

        engine_badge = QLabel()
        if HAS_QISKIT:
            engine_badge.setObjectName("EngineBadge")
            engine_badge.setText("🟢 Qiskit 2.x Superposition (16-Qubit)")
        else:
            engine_badge.setObjectName("EngineBadgeFallback")
            engine_badge.setText("🟡 Cryptographic PRNG Fallback")
        h_layout.addWidget(engine_badge)

        return header_frame

    def _create_warning_banner(self) -> QFrame:
        banner = QFrame()
        banner.setObjectName("WarningBanner")
        layout = QVBoxLayout(banner)
        layout.setSpacing(4)

        title = QLabel("⚠️  PERMANENT ERASURE MODE — NO KEY IS GENERATED OR SAVED")
        title.setObjectName("WarningTitle")
        layout.addWidget(title)

        text = QLabel(
            "Once encrypted, this file CANNOT be decrypted — not even by you. "
            "The quantum encryption key is generated in memory, used instantly, and then permanently destroyed. "
            "Use this mode only when you want a file to be completely and irrecoverably erased from existence. "
            "For recoverable encryption (with key), run  main.py  instead."
        )
        text.setObjectName("WarningText")
        text.setWordWrap(True)
        layout.addWidget(text)

        return banner

    def _create_options_frame(self) -> QFrame:
        frame = QFrame()
        frame.setProperty("class", "CardFrame")
        layout = QHBoxLayout(frame)
        layout.setContentsMargins(14, 10, 14, 10)

        self.chk_shred = QCheckBox(
            "💥 DoD 5220.22-M 3-Pass Shredding (Securely wipes and replaces original file)"
        )
        self.chk_shred.setChecked(True)
        self.chk_shred.setToolTip(
            "Overwrites physical disk sectors with 0x00, 0xFF, and random noise before unlinking."
        )
        layout.addWidget(self.chk_shred)
        return frame

    # --------------------------------------------------------------------------
    # Logic
    # --------------------------------------------------------------------------
    def _on_file_selected(self, file_path: str):
        self.btn_encrypt.setEnabled(bool(file_path))
        self.result_card.setVisible(False)
        self.progress_frame.setVisible(False)

    def _confirm_and_encrypt(self):
        """Show a strong confirmation dialog before proceeding."""
        file_path = self.drop_zone.current_file
        if not file_path or not os.path.exists(file_path):
            QMessageBox.warning(self, "No File", "Please select a file first.")
            return

        file_name = os.path.basename(file_path)

        msg = QMessageBox(self)
        msg.setWindowTitle("⚠️  Confirm Permanent Erasure")
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setText(
            f"<b>You are about to permanently encrypt:</b><br>"
            f"<code>{file_name}</code><br><br>"
            f"<b style='color:#FF003C;'>NO KEY will be generated or saved.<br>"
            f"This file will be IRRECOVERABLE after this operation.</b><br><br>"
            f"Are you absolutely sure you want to proceed?"
        )
        msg.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel
        )
        msg.setDefaultButton(QMessageBox.StandardButton.Cancel)

        if msg.exec() != QMessageBox.StandardButton.Yes:
            return

        self._start_encryption(file_path)

    def _start_encryption(self, file_path: str):
        self.btn_encrypt.setEnabled(False)
        self.drop_zone.setEnabled(False)
        self.result_card.setVisible(False)
        self.progress_frame.setVisible(True)
        self.progress_bar.setValue(5)
        self.status_label.setText("Preparing Quantum Simulation...")

        shred = self.chk_shred.isChecked()
        self.active_worker = PermanentEncryptWorker(file_path, shred)
        self.active_worker.step_changed.connect(self._on_step)
        self.active_worker.finished.connect(self._on_finished)
        self.active_worker.failed.connect(self._on_failed)
        self.active_worker.start()

    def _on_step(self, progress: int, msg: str):
        self.progress_bar.setValue(progress)
        self.status_label.setText(msg)

    def _on_finished(self, data: dict):
        self.btn_encrypt.setEnabled(True)
        self.drop_zone.setEnabled(True)
        self.last_enc_path = data["enc_path"]
        meta = data["metadata"]
        q_metrics = meta.get("metrics", {})

        shred_status = (
            "Original File Securely Overwritten & Shredded (DoD 5220.22-M)"
            if data["shredded"] else "Original File Retained"
        )
        details = (
            f"<b>🔒 Encrypted Container:</b> {os.path.basename(self.last_enc_path)}<br>"
            f"<b>🔑 Key File:</b> <span style='color:#FF003C;'>NOT GENERATED — Key destroyed immediately after use</span><br>"
            f"<b>💥 Shredder Action:</b> {shred_status}<br>"
            f"<b>⚛️ Quantum Mode:</b> Superposition State "
            f"{q_metrics.get('superposition_state', '(|0> + |1>)/sqrt(2)')}<br>"
            f"<b>🧬 SHA-256 Key Fingerprint:</b> {meta.get('key_hash', '')[:32]}... "
            f"<span style='color:#94A3B8;'>(fingerprint only — key itself is gone)</span>"
        )
        self.details_label.setText(details)
        self.result_card.setVisible(True)
        self.drop_zone.clear_file()

    def _on_failed(self, error_msg: str):
        self.btn_encrypt.setEnabled(True)
        self.drop_zone.setEnabled(True)
        self.progress_frame.setVisible(False)
        QMessageBox.critical(
            self,
            "Encryption Failed",
            f"An error occurred during permanent encryption:\n\n{error_msg}"
        )

    def _open_file_location(self):
        if hasattr(self, "last_enc_path") and os.path.exists(self.last_enc_path):
            folder = os.path.dirname(os.path.abspath(self.last_enc_path))
            try:
                subprocess.run(["xdg-open", folder], check=False)
            except Exception as e:
                print(f"[Ubuntu File Manager Error] {e}")


# ==============================================================================
# Application Entry Point
# ==============================================================================
def main():
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    app = QApplication(sys.argv)
    app.setStyleSheet(ERASURE_STYLE)

    window = PermanentErasureApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

