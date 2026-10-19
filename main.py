"""
QuantumVault - Modern Quantum Cryptographic GUI Application
Simulates Quantum Superposition (Qiskit 2.x) and BB84 Key Distribution,
AES-256-GCM Authenticated Encryption, and DoD 5220.22-M 3-Pass File Shredding.
"""

import os
import sys
import time
import base64
import subprocess
from typing import Optional, Dict, Any

from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize, QUrl
from PyQt6.QtGui import QFont, QColor, QIcon, QCursor, QDragEnterEvent, QDropEvent
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QFileDialog, QMessageBox, QCheckBox,
    QProgressBar, QFrame, QStackedWidget, QTextEdit, QLineEdit,
    QGraphicsDropShadowEffect
)

from quantum_crypto import QuantumFileCryptor, HAS_QISKIT


# ==============================================================================
# Modern Sci-Fi / Cyber Quantum Stylesheet
# ==============================================================================
MODERN_STYLE = """
QMainWindow {
    background-color: #0A0E1A;
    color: #F8FAFC;
    font-family: 'Segoe UI', Arial, sans-serif;
}

QWidget {
    background-color: #0A0E1A;
    color: #F8FAFC;
}

/* Header Container */
#HeaderFrame {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #101827, stop:0.5 #162035, stop:1 #0F172A);
    border-bottom: 2px solid #00F0FF;
    padding: 14px 20px;
}

#AppTitle {
    color: #00F0FF;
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

/* Mode Switcher Buttons */
#NavContainer {
    background-color: #111827;
    border: 1px solid #1E293B;
    border-radius: 8px;
    padding: 3px;
}

QPushButton.NavBtn {
    background-color: transparent;
    color: #94A3B8;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: bold;
}

QPushButton.NavBtn:hover {
    color: #F8FAFC;
    background-color: #1E293B;
}

QPushButton.NavBtnActive {
    background-color: #00F0FF;
    color: #0A0E1A;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: 800;
}

/* Card Containers */
QFrame.CardFrame {
    background-color: #111827;
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 16px;
}

/* Drop Zone */
QFrame#DropZone {
    background-color: #0D1424;
    border: 2px dashed #334155;
    border-radius: 14px;
    padding: 24px;
}

QFrame#DropZone:hover {
    border: 2px dashed #00F0FF;
    background-color: #101B30;
}

QFrame#DropZoneActive {
    border: 2px solid #00F0FF;
    background-color: #0F223D;
}

/* Primary Action Buttons */
QPushButton#PrimaryActionBtn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00F0FF, stop:1 #0284C7);
    color: #0A0E1A;
    border: none;
    border-radius: 8px;
    padding: 12px 24px;
    font-size: 14px;
    font-weight: bold;
    letter-spacing: 0.5px;
}

QPushButton#PrimaryActionBtn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #38BDF8, stop:1 #00F0FF);
}

QPushButton#PrimaryActionBtn:pressed {
    background-color: #0284C7;
}

QPushButton#PrimaryActionBtn:disabled {
    background-color: #1E293B;
    color: #64748B;
    border: 1px solid #334155;
}

/* Secondary Buttons */
QPushButton.SecondaryBtn {
    background-color: #1E293B;
    color: #E2E8F0;
    border: 1px solid #334155;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 12px;
    font-weight: bold;
}

QPushButton.SecondaryBtn:hover {
    background-color: #334155;
    color: #00F0FF;
    border-color: #00F0FF;
}

/* Progress Bar */
QProgressBar {
    background-color: #0D1424;
    border: 1px solid #1E293B;
    border-radius: 6px;
    height: 12px;
    text-align: center;
    color: transparent;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00F0FF, stop:0.5 #10B981, stop:1 #8B5CF6);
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
    border: 1px solid #334155;
    border-radius: 4px;
    background-color: #0D1424;
}

QCheckBox::indicator:hover {
    border-color: #00F0FF;
}

QCheckBox::indicator:checked {
    background-color: #00F0FF;
    border-color: #00F0FF;
    image: none;
}

/* Line Edits */
QLineEdit {
    background-color: #0D1424;
    border: 1px solid #1E293B;
    border-radius: 6px;
    padding: 8px 12px;
    color: #F8FAFC;
    font-size: 12px;
}

QLineEdit:focus {
    border: 1px solid #00F0FF;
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
# Worker Threads (Asynchronous Background Processing)
# ==============================================================================
class EncryptWorker(QThread):
    """Background worker for Quantum Encryption and DoD Shredding."""
    step_changed = pyqtSignal(int, str)
    finished = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, file_path: str, shred_original: bool, use_bb84: bool):
        super().__init__()
        self.file_path = file_path
        self.shred_original = shred_original
        self.use_bb84 = use_bb84

    def run(self):
        try:
            self.step_changed.emit(15, "⚛️ Initializing 16-Qubit Hadamard Superposition Register...")
            time.sleep(0.2)

            cryptor = QuantumFileCryptor()

            if self.use_bb84:
                self.step_changed.emit(35, "📡 Simulating BB84 Quantum Key Exchange & QBER Eavesdropping Check...")
            else:
                self.step_changed.emit(35, "🎲 Sampling Quantum Superposition Measurement Collapses...")
            time.sleep(0.2)

            self.step_changed.emit(65, "🔐 Encrypting Payload with AES-256-GCM Authenticated Cipher...")
            time.sleep(0.2)

            if self.shred_original:
                self.step_changed.emit(85, "💥 Executing DoD 5220.22-M 3-Pass Physical Disk Overwrite (0x00, 0xFF, Noise)...")
            else:
                self.step_changed.emit(85, "💾 Writing Encrypted File Container (.qenc)...")
            time.sleep(0.2)

            enc_path, key_path, metadata = cryptor.encrypt_file(
                self.file_path,
                shred_original=self.shred_original,
                use_bb84=self.use_bb84
            )

            self.step_changed.emit(95, "🔑 Exporting Secret Quantum Key Report (.txt)...")
            time.sleep(0.1)

            self.step_changed.emit(100, "✅ Successfully Secured & Replaced!")
            self.finished.emit({
                "enc_path": enc_path,
                "key_path": key_path,
                "metadata": metadata,
                "shredded": self.shred_original
            })
        except Exception as e:
            self.failed.emit(str(e))


class DecryptWorker(QThread):
    """Background worker for Decryption."""
    step_changed = pyqtSignal(int, str)
    finished = pyqtSignal(str)
    failed = pyqtSignal(str)

    def __init__(self, enc_path: str, key_info: str):
        super().__init__()
        self.enc_path = enc_path
        self.key_info = key_info

    def run(self):
        try:
            self.step_changed.emit(25, "🔍 Reading .qenc Header & Verifying Magic Bytes...")
            time.sleep(0.2)

            cryptor = QuantumFileCryptor()
            self.step_changed.emit(50, "🔑 Decoding & Validating 256-bit Quantum Key...")
            time.sleep(0.2)

            self.step_changed.emit(75, "🔓 Decrypting AES-256-GCM Payload & Verifying Tag...")
            time.sleep(0.2)

            restored_path = cryptor.decrypt_file(self.enc_path, self.key_info)

            self.step_changed.emit(100, "✅ File Successfully Restored!")
            self.finished.emit(restored_path)
        except Exception as e:
            self.failed.emit(str(e))


# ==============================================================================
# Interactive Drag-and-Drop File Zone
# ==============================================================================
class DropZone(QFrame):
    """Interactive drag & drop file selection zone with visual state indicators."""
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
        self.title_label.setStyleSheet("font-size: 15px; font-weight: bold; color: #F8FAFC; background: transparent;")
        layout.addWidget(self.title_label)

        self.subtitle_label = QLabel("Click anywhere or drag a file from your computer")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle_label.setStyleSheet("font-size: 12px; color: #64748B; background: transparent;")
        layout.addWidget(self.subtitle_label)

        # File info display container (initially hidden)
        self.info_widget = QWidget()
        self.info_widget.setStyleSheet("background: transparent;")
        info_layout = QHBoxLayout(self.info_widget)
        info_layout.setContentsMargins(10, 6, 10, 6)

        self.file_name_badge = QLabel("")
        self.file_name_badge.setStyleSheet(
            "background-color: #1E293B; color: #00F0FF; padding: 6px 14px; "
            "border-radius: 6px; font-weight: bold; font-size: 13px; border: 1px solid #334155;"
        )
        info_layout.addWidget(self.file_name_badge)

        self.clear_btn = QPushButton("✕ Clear")
        self.clear_btn.setStyleSheet(
            "background-color: #450A0A; color: #F87171; border: 1px solid #991B1B; "
            "border-radius: 6px; padding: 6px 12px; font-size: 12px; font-weight: bold;"
        )
        self.clear_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.clear_btn.clicked.connect(self.clear_file)
        info_layout.addWidget(self.clear_btn)

        self.info_widget.setVisible(False)
        layout.addWidget(self.info_widget)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            # If click was on clear button, it's handled by clear_btn.
            # Otherwise open file dialog.
            self.browse_file()

    def browse_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Target File",
            "",
            self.filter_text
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
            self.setStyleSheet("border: 2px dashed #00F0FF; background-color: #101B30;")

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
# Main Application Window
# ==============================================================================
class QuantumVaultApp(QMainWindow):
    """Sleek QuantumVault GUI Window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("QuantumVault - Quantum Cryptographic File Encryption & Erasure")
        self.setMinimumSize(780, 720)
        self.resize(820, 760)

        # Central Widget & Main Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Header Banner
        main_layout.addWidget(self._create_header())

        # Content Container
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(24, 16, 24, 20)
        content_layout.setSpacing(16)
        main_layout.addWidget(content_container, 1)

        # 2. Mode Switcher (Encrypt vs Decrypt)
        content_layout.addWidget(self._create_mode_switcher())

        # 3. Stacked Pages
        self.stacked_widget = QStackedWidget()
        self.encrypt_page = self._create_encrypt_page()
        self.decrypt_page = self._create_decrypt_page()
        self.stacked_widget.addWidget(self.encrypt_page)
        self.stacked_widget.addWidget(self.decrypt_page)
        content_layout.addWidget(self.stacked_widget, 1)

        # Active workers
        self.active_worker: Optional[QThread] = None

    def _create_header(self) -> QFrame:
        header_frame = QFrame()
        header_frame.setObjectName("HeaderFrame")
        h_layout = QHBoxLayout(header_frame)
        h_layout.setContentsMargins(20, 10, 20, 10)

        title_box = QVBoxLayout()
        title_box.setSpacing(2)

        title_label = QLabel("⚛️ QUANTUMVAULT")
        title_label.setObjectName("AppTitle")
        title_box.addWidget(title_label)

        sub_label = QLabel("Qiskit Superposition Entropy • BB84 Protocol • AES-256-GCM • DoD 3-Pass Shredder")
        sub_label.setObjectName("AppSubtitle")
        title_box.addWidget(sub_label)

        h_layout.addLayout(title_box)
        h_layout.addStretch()

        # Engine Badge
        engine_badge = QLabel()
        if HAS_QISKIT:
            engine_badge.setObjectName("EngineBadge")
            engine_badge.setText("🟢 Qiskit 2.x Superposition (16-Qubit)")
            engine_badge.setToolTip("Quantum circuits place 16-qubit registers into uniform superposition to sample cryptographic entropy.")
        else:
            engine_badge.setObjectName("EngineBadgeFallback")
            engine_badge.setText("🟡 Cryptographic PRNG Fallback")
            engine_badge.setToolTip("Qiskit is not detected. Using OS high-entropy cryptographic PRNG.")
        h_layout.addWidget(engine_badge)

        return header_frame

    def _create_mode_switcher(self) -> QWidget:
        container = QWidget()
        h_layout = QHBoxLayout(container)
        h_layout.setContentsMargins(0, 0, 0, 0)
        h_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        nav_frame = QFrame()
        nav_frame.setObjectName("NavContainer")
        nav_layout = QHBoxLayout(nav_frame)
        nav_layout.setContentsMargins(4, 4, 4, 4)
        nav_layout.setSpacing(4)

        self.btn_mode_encrypt = QPushButton("🔒 Encrypt & Replace File")
        self.btn_mode_encrypt.setProperty("class", "NavBtnActive")
        self.btn_mode_encrypt.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_mode_encrypt.clicked.connect(lambda: self.switch_mode(0))
        nav_layout.addWidget(self.btn_mode_encrypt)

        self.btn_mode_decrypt = QPushButton("🔓 Decrypt File")
        self.btn_mode_decrypt.setProperty("class", "NavBtn")
        self.btn_mode_decrypt.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_mode_decrypt.clicked.connect(lambda: self.switch_mode(1))
        nav_layout.addWidget(self.btn_mode_decrypt)

        h_layout.addWidget(nav_frame)
        return container

    def switch_mode(self, index: int):
        self.stacked_widget.setCurrentIndex(index)
        if index == 0:
            self.btn_mode_encrypt.setProperty("class", "NavBtnActive")
            self.btn_mode_decrypt.setProperty("class", "NavBtn")
        else:
            self.btn_mode_encrypt.setProperty("class", "NavBtn")
            self.btn_mode_decrypt.setProperty("class", "NavBtnActive")
        self.btn_mode_encrypt.style().polish(self.btn_mode_encrypt)
        self.btn_mode_decrypt.style().polish(self.btn_mode_decrypt)

    # ==========================================================================
    # Encrypt Page
    # ==========================================================================
    def _create_encrypt_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        # 1. Drop Zone
        self.enc_drop_zone = DropZone(
            filter_text="All Files (*.*)",
            default_hint="Drop file here to Encrypt & Securely Replace"
        )
        self.enc_drop_zone.file_selected.connect(self._on_enc_file_selected)
        layout.addWidget(self.enc_drop_zone)

        # 2. Options Frame
        opts_frame = QFrame()
        opts_frame.setProperty("class", "CardFrame")
        opts_layout = QHBoxLayout(opts_frame)
        opts_layout.setContentsMargins(14, 10, 14, 10)

        self.chk_shred = QCheckBox("💥 DoD 5220.22-M 3-Pass Shredding (Securely wipes and replaces original file)")
        self.chk_shred.setChecked(True)
        self.chk_shred.setToolTip("Overwrites physical disk sectors with 0x00, 0xFF, and random noise before unlinking.")
        opts_layout.addWidget(self.chk_shred)

        self.chk_bb84 = QCheckBox("⚛️ BB84 Quantum Key Exchange")
        self.chk_bb84.setChecked(True)
        self.chk_bb84.setToolTip("Simulates Alice & Bob measurement bases, sifting, and QBER eavesdropper detection.")
        opts_layout.addWidget(self.chk_bb84)

        layout.addWidget(opts_frame)

        # 3. Action Button
        self.btn_encrypt = QPushButton("⚡ Encrypt & Secure File")
        self.btn_encrypt.setObjectName("PrimaryActionBtn")
        self.btn_encrypt.setEnabled(False)
        self.btn_encrypt.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_encrypt.clicked.connect(self.start_encryption)
        layout.addWidget(self.btn_encrypt)

        # 4. Progress Area
        self.enc_progress_frame = QFrame()
        self.enc_progress_frame.setProperty("class", "CardFrame")
        prog_layout = QVBoxLayout(self.enc_progress_frame)
        prog_layout.setSpacing(8)

        self.enc_status_label = QLabel("Ready")
        self.enc_status_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #00F0FF;")
        prog_layout.addWidget(self.enc_status_label)

        self.enc_progress_bar = QProgressBar()
        self.enc_progress_bar.setRange(0, 100)
        self.enc_progress_bar.setValue(0)
        prog_layout.addWidget(self.enc_progress_bar)

        self.enc_progress_frame.setVisible(False)
        layout.addWidget(self.enc_progress_frame)

        # 5. Success Card (Result)
        self.enc_result_card = QFrame()
        self.enc_result_card.setProperty("class", "CardFrame")
        self.enc_result_card.setStyleSheet("QFrame.CardFrame { border: 1px solid #10B981; background-color: #062319; }")
        res_layout = QVBoxLayout(self.enc_result_card)
        res_layout.setSpacing(10)

        res_header = QLabel("🎉 Encryption Complete: Original File Replaced & Key Generated")
        res_header.setStyleSheet("font-size: 15px; font-weight: bold; color: #34D399;")
        res_layout.addWidget(res_header)

        self.enc_details_label = QLabel("")
        self.enc_details_label.setStyleSheet("font-size: 12px; color: #CBD5E1; line-height: 1.4;")
        self.enc_details_label.setWordWrap(True)
        res_layout.addWidget(self.enc_details_label)

        # Action Buttons Row
        btn_row = QHBoxLayout()
        btn_row.setSpacing(8)

        self.btn_open_folder = QPushButton("📂 Open in File Explorer")
        self.btn_open_folder.setProperty("class", "SecondaryBtn")
        self.btn_open_folder.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_open_folder.clicked.connect(self._open_file_location)
        btn_row.addWidget(self.btn_open_folder)

        self.btn_copy_key = QPushButton("📋 Copy Secret Key")
        self.btn_copy_key.setProperty("class", "SecondaryBtn")
        self.btn_copy_key.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_copy_key.clicked.connect(self._copy_secret_key)
        btn_row.addWidget(self.btn_copy_key)

        self.btn_open_key_file = QPushButton("📄 View Key Report (.txt)")
        self.btn_open_key_file.setProperty("class", "SecondaryBtn")
        self.btn_open_key_file.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_open_key_file.clicked.connect(self._open_key_file)
        btn_row.addWidget(self.btn_open_key_file)

        btn_row.addStretch()
        res_layout.addLayout(btn_row)

        self.enc_result_card.setVisible(False)
        layout.addWidget(self.enc_result_card)

        layout.addStretch()
        return page

    def _on_enc_file_selected(self, file_path: str):
        self.btn_encrypt.setEnabled(bool(file_path))
        self.enc_result_card.setVisible(False)
        self.enc_progress_frame.setVisible(False)

    def start_encryption(self):
        file_path = self.enc_drop_zone.current_file
        if not file_path or not os.path.exists(file_path):
            QMessageBox.warning(self, "No File", "Please select a file to encrypt.")
            return

        # Prepare UI
        self.btn_encrypt.setEnabled(False)
        self.enc_drop_zone.setEnabled(False)
        self.enc_result_card.setVisible(False)
        self.enc_progress_frame.setVisible(True)
        self.enc_progress_bar.setValue(5)
        self.enc_status_label.setText("Preparing Quantum Simulation...")

        shred = self.chk_shred.isChecked()
        bb84 = self.chk_bb84.isChecked()

        self.active_worker = EncryptWorker(file_path, shred, bb84)
        self.active_worker.step_changed.connect(self._on_enc_step)
        self.active_worker.finished.connect(self._on_enc_finished)
        self.active_worker.failed.connect(self._on_enc_failed)
        self.active_worker.start()

    def _on_enc_step(self, progress: int, msg: str):
        self.enc_progress_bar.setValue(progress)
        self.enc_status_label.setText(msg)

    def _on_enc_finished(self, data: dict):
        self.btn_encrypt.setEnabled(True)
        self.enc_drop_zone.setEnabled(True)
        self.last_enc_path = data["enc_path"]
        self.last_key_path = data["key_path"]
        self.last_key_b64 = data["metadata"]["key_b64"]
        meta = data["metadata"]
        q_metrics = meta.get("metrics", {})

        shred_status = "Original File Securely Overwritten & Shredded (DoD 5220.22-M)" if data["shredded"] else "Original File Retained"
        details = (
            f"<b>🔒 Encrypted Container:</b> {os.path.basename(self.last_enc_path)}<br>"
            f"<b>🔑 Key Report File:</b> {os.path.basename(self.last_key_path)}<br>"
            f"<b>💥 Shredder Action:</b> {shred_status}<br>"
            f"<b>📡 BB84 QBER:</b> {q_metrics.get('qber', '0.00%')} ({q_metrics.get('channel_status', 'SECURE')})<br>"
            f"<b>🧬 SHA-256 Key Fingerprint:</b> {meta.get('key_hash')[:32]}..."
        )
        self.enc_details_label.setText(details)
        self.enc_result_card.setVisible(True)
        self.enc_drop_zone.clear_file()

    def _on_enc_failed(self, error_msg: str):
        self.btn_encrypt.setEnabled(True)
        self.enc_drop_zone.setEnabled(True)
        self.enc_progress_frame.setVisible(False)
        QMessageBox.critical(self, "Encryption Failed", f"An error occurred during encryption:\n\n{error_msg}")

    def _open_file_location(self):
        if hasattr(self, 'last_enc_path') and os.path.exists(self.last_enc_path):
            folder = os.path.dirname(os.path.abspath(self.last_enc_path))
            try:
                # Windows select file
                subprocess.run(['explorer', '/select,', os.path.normpath(self.last_enc_path)])
            except Exception:
                os.startfile(folder)

    def _copy_secret_key(self):
        if hasattr(self, 'last_key_b64'):
            QApplication.clipboard().setText(self.last_key_b64)
            self.btn_copy_key.setText("✅ Key Copied!")
            self.btn_copy_key.setStyleSheet("color: #34D399; border-color: #10B981;")

    def _open_key_file(self):
        if hasattr(self, 'last_key_path') and os.path.exists(self.last_key_path):
            os.startfile(self.last_key_path)

    # ==========================================================================
    # Decrypt Page
    # ==========================================================================
    def _create_decrypt_page(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(14)

        # 1. Drop Zone for Encrypted File
        self.dec_drop_zone = DropZone(
            filter_text="Quantum Vault Encrypted (*.qenc);;All Files (*.*)",
            default_hint="Drop .qenc Encrypted File here to Decrypt"
        )
        self.dec_drop_zone.file_selected.connect(self._on_dec_file_selected)
        layout.addWidget(self.dec_drop_zone)

        # 2. Key Input Selection Box
        key_frame = QFrame()
        key_frame.setProperty("class", "CardFrame")
        key_layout = QVBoxLayout(key_frame)
        key_layout.setSpacing(8)

        key_title = QLabel("🔑 Quantum Secret Key or Key File (.txt):")
        key_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #F8FAFC;")
        key_layout.addWidget(key_title)

        key_input_row = QHBoxLayout()
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("Select key .txt report or paste Base64 key string here...")
        key_input_row.addWidget(self.key_input, 1)

        self.btn_browse_key = QPushButton("Browse Key File")
        self.btn_browse_key.setProperty("class", "SecondaryBtn")
        self.btn_browse_key.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_browse_key.clicked.connect(self._browse_key_file)
        key_input_row.addWidget(self.btn_browse_key)

        key_layout.addLayout(key_input_row)
        layout.addWidget(key_frame)

        # 3. Decrypt Button
        self.btn_decrypt = QPushButton("🔓 Decrypt & Restore File")
        self.btn_decrypt.setObjectName("PrimaryActionBtn")
        self.btn_decrypt.setEnabled(False)
        self.btn_decrypt.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_decrypt.clicked.connect(self.start_decryption)
        layout.addWidget(self.btn_decrypt)

        # 4. Decrypt Progress
        self.dec_progress_frame = QFrame()
        self.dec_progress_frame.setProperty("class", "CardFrame")
        d_prog_layout = QVBoxLayout(self.dec_progress_frame)
        d_prog_layout.setSpacing(8)

        self.dec_status_label = QLabel("Ready")
        self.dec_status_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #00F0FF;")
        d_prog_layout.addWidget(self.dec_status_label)

        self.dec_progress_bar = QProgressBar()
        self.dec_progress_bar.setRange(0, 100)
        self.dec_progress_bar.setValue(0)
        d_prog_layout.addWidget(self.dec_progress_bar)

        self.dec_progress_frame.setVisible(False)
        layout.addWidget(self.dec_progress_frame)

        # 5. Decrypt Success Result
        self.dec_result_card = QFrame()
        self.dec_result_card.setProperty("class", "CardFrame")
        self.dec_result_card.setStyleSheet("QFrame.CardFrame { border: 1px solid #10B981; background-color: #062319; }")
        d_res_layout = QVBoxLayout(self.dec_result_card)
        d_res_layout.setSpacing(10)

        d_res_header = QLabel("🎉 File Decrypted & Restored Successfully!")
        d_res_header.setStyleSheet("font-size: 15px; font-weight: bold; color: #34D399;")
        d_res_layout.addWidget(d_res_header)

        self.dec_details_label = QLabel("")
        self.dec_details_label.setStyleSheet("font-size: 12px; color: #CBD5E1;")
        d_res_layout.addWidget(self.dec_details_label)

        d_btn_row = QHBoxLayout()
        self.btn_open_dec_file = QPushButton("📂 Open Restored File")
        self.btn_open_dec_file.setProperty("class", "SecondaryBtn")
        self.btn_open_dec_file.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.btn_open_dec_file.clicked.connect(self._open_restored_file)
        d_btn_row.addWidget(self.btn_open_dec_file)
        d_btn_row.addStretch()
        d_res_layout.addLayout(d_btn_row)

        self.dec_result_card.setVisible(False)
        layout.addWidget(self.dec_result_card)

        layout.addStretch()
        return page

    def _on_dec_file_selected(self, file_path: str):
        self.btn_decrypt.setEnabled(bool(file_path))
        self.dec_result_card.setVisible(False)
        self.dec_progress_frame.setVisible(False)

        # Auto-detect companion key file if present in the same directory!
        if file_path:
            base_no_ext = file_path
            if file_path.endswith(".qenc"):
                base_no_ext = file_path[:-5]
            expected_key = os.path.splitext(base_no_ext)[0] + "_quantum_key.txt"
            if os.path.exists(expected_key):
                self.key_input.setText(expected_key)

    def _browse_key_file(self):
        key_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select Quantum Key File",
            "",
            "Key Text Reports (*_quantum_key.txt *.txt);;All Files (*.*)"
        )
        if key_path:
            self.key_input.setText(key_path)

    def start_decryption(self):
        enc_path = self.dec_drop_zone.current_file
        key_info = self.key_input.text().strip()

        if not enc_path or not os.path.exists(enc_path):
            QMessageBox.warning(self, "No File", "Please select an encrypted (.qenc) file.")
            return

        if not key_info:
            QMessageBox.warning(self, "No Key", "Please provide the key text file or paste the Base64 key string.")
            return

        self.btn_decrypt.setEnabled(False)
        self.dec_drop_zone.setEnabled(False)
        self.dec_result_card.setVisible(False)
        self.dec_progress_frame.setVisible(True)
        self.dec_progress_bar.setValue(10)
        self.dec_status_label.setText("Verifying Key and Signature...")

        self.active_worker = DecryptWorker(enc_path, key_info)
        self.active_worker.step_changed.connect(self._on_dec_step)
        self.active_worker.finished.connect(self._on_dec_finished)
        self.active_worker.failed.connect(self._on_dec_failed)
        self.active_worker.start()

    def _on_dec_step(self, progress: int, msg: str):
        self.dec_progress_bar.setValue(progress)
        self.dec_status_label.setText(msg)

    def _on_dec_finished(self, restored_path: str):
        self.btn_decrypt.setEnabled(True)
        self.dec_drop_zone.setEnabled(True)
        self.last_restored_path = restored_path
        self.dec_details_label.setText(
            f"<b>Restored File:</b> {os.path.basename(restored_path)}<br>"
            f"<b>Location:</b> {restored_path}<br>"
            f"<b>Integrity:</b> Verified via AES-256-GCM authentication tag."
        )
        self.dec_result_card.setVisible(True)

    def _on_dec_failed(self, error_msg: str):
        self.btn_decrypt.setEnabled(True)
        self.dec_drop_zone.setEnabled(True)
        self.dec_progress_frame.setVisible(False)
        QMessageBox.critical(self, "Decryption Failed", f"Could not decrypt file:\n\n{error_msg}")

    def _open_restored_file(self):
        if hasattr(self, 'last_restored_path') and os.path.exists(self.last_restored_path):
            folder = os.path.dirname(os.path.abspath(self.last_restored_path))
            try:
                subprocess.run(['explorer', '/select,', os.path.normpath(self.last_restored_path)])
            except Exception:
                os.startfile(folder)


# ==============================================================================
# Application Entry Point
# ==============================================================================
def main():
    # Enable High-DPI scaling
    os.environ["QT_AUTO_SCREEN_SCALE_FACTOR"] = "1"
    app = QApplication(sys.argv)
    app.setStyleSheet(MODERN_STYLE)

    window = QuantumVaultApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
