"""
Screen2Excel - Settings Page
Theme toggle, OCR info, cache management, and about section.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFrame, QComboBox, QGroupBox, QMessageBox
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont

from core.session import SessionManager
from utils.constants import APP_NAME, APP_VERSION


class SettingsPage(QWidget):
    """Application settings page."""

    theme_changed = Signal(str)  # 'dark' or 'light'

    def __init__(self, parent=None):
        super().__init__(parent)
        self.session = SessionManager()
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        # Header
        header = QLabel("⚙️  Settings")
        header.setObjectName("pageHeader")
        f = QFont()
        f.setPointSize(22)
        f.setBold(True)
        header.setFont(f)
        layout.addWidget(header)

        # Appearance group
        appearance = QGroupBox("Appearance")
        appearance.setObjectName("settingsGroup")
        a_layout = QHBoxLayout(appearance)

        a_layout.addWidget(QLabel("Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark Mode", "Light Mode"])
        self.theme_combo.setFixedWidth(180)
        self.theme_combo.setFixedHeight(36)
        current = self.session.get_theme()
        self.theme_combo.setCurrentIndex(0 if current == "dark" else 1)
        self.theme_combo.currentIndexChanged.connect(self._on_theme_changed)
        a_layout.addWidget(self.theme_combo)
        a_layout.addStretch()
        layout.addWidget(appearance)

        # OCR Engine group
        ocr_group = QGroupBox("OCR Engine")
        ocr_group.setObjectName("settingsGroup")
        o_layout = QVBoxLayout(ocr_group)

        self.engine_label = QLabel("Engine: EasyOCR")
        self.engine_label.setObjectName("settingsValue")
        o_layout.addWidget(self.engine_label)

        self.version_label = QLabel("Version: checking...")
        self.version_label.setObjectName("settingsValue")
        o_layout.addWidget(self.version_label)

        self.status_label = QLabel("Status: checking...")
        self.status_label.setObjectName("settingsValue")
        o_layout.addWidget(self.status_label)

        self._check_ocr_status()
        layout.addWidget(ocr_group)

        # Cache group
        cache_group = QGroupBox("Data Management")
        cache_group.setObjectName("settingsGroup")
        c_layout = QHBoxLayout(cache_group)

        clear_btn = QPushButton("🗑️  Clear Settings Cache")
        clear_btn.setObjectName("secondaryButton")
        clear_btn.setFixedHeight(36)
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.clicked.connect(self._clear_cache)
        c_layout.addWidget(clear_btn)
        c_layout.addStretch()
        layout.addWidget(cache_group)

        # About group
        about = QGroupBox("About")
        about.setObjectName("settingsGroup")
        ab_layout = QVBoxLayout(about)

        ab_layout.addWidget(QLabel(f"📦  {APP_NAME} v{APP_VERSION}"))
        ab_layout.addWidget(QLabel("🔧  Built with Python, PySide6, EasyOCR"))
        ab_layout.addWidget(QLabel("📄  Converts screenshot images to Excel"))
        ab_layout.addWidget(QLabel("💡  AI-powered OCR with smart data cleaning"))
        layout.addWidget(about)

        layout.addStretch()

    def _on_theme_changed(self, index):
        theme = "dark" if index == 0 else "light"
        self.session.set_theme(theme)
        self.theme_changed.emit(theme)

    def _check_ocr_status(self):
        try:
            from ocr.engine import OCREngine
            engine = OCREngine()
            info = engine.get_engine_info()
            self.version_label.setText(f"Version: {info.get('version', 'N/A')}")
            if info['available']:
                self.status_label.setText("Status: ✅ Available")
                self.status_label.setStyleSheet("color: #3fb950;")
            else:
                self.status_label.setText("Status: ❌ Not installed")
                self.status_label.setStyleSheet("color: #f85149;")
        except Exception as e:
            self.status_label.setText(f"Status: ⚠️ Error - {e}")
            self.status_label.setStyleSheet("color: #d29922;")

    def _clear_cache(self):
        reply = QMessageBox.question(
            self, "Clear Cache",
            "This will reset all saved preferences. Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.session.clear_cache()
            QMessageBox.information(self, "Done", "Settings cache cleared.")
