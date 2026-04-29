"""
Screen2Excel - Main Window
Central application window with sidebar navigation, stacked pages,
progress overlay, and toast notifications.
"""

import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QStackedWidget, QMessageBox, QFileDialog
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QIcon
import pandas as pd

from ui.widgets.sidebar import Sidebar
from ui.widgets.progress_overlay import ProgressOverlay
from ui.widgets.toast import Toast
from ui.upload_page import UploadPage
from ui.preview_page import PreviewPage
from ui.export_page import ExportPage
from ui.settings_page import SettingsPage
from core.session import SessionManager
from utils.threads import OCRWorker
from utils.constants import (
    WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT,
    WINDOW_DEFAULT_WIDTH, WINDOW_DEFAULT_HEIGHT,
    PAGE_UPLOAD, PAGE_PREVIEW, PAGE_EXPORT, PAGE_SETTINGS,
    APP_NAME, APP_VERSION, SESSION_FILTER
)


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.session = SessionManager()
        self._ocr_worker = None
        self._current_df = pd.DataFrame()

        self._setup_window()
        self._setup_ui()
        self._restore_state()

    def _setup_window(self):
        self.setWindowTitle(f"{APP_NAME} — Screenshot to Excel Converter")
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resize(WINDOW_DEFAULT_WIDTH, WINDOW_DEFAULT_HEIGHT)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = Sidebar()
        self.sidebar.page_changed.connect(self._switch_page)
        main_layout.addWidget(self.sidebar)

        # Content area
        content_container = QWidget()
        content_container.setObjectName("contentArea")
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)

        # Stacked pages
        self.stack = QStackedWidget()
        self.stack.setObjectName("pageStack")

        self.upload_page = UploadPage()
        self.upload_page.start_ocr.connect(self._start_ocr)
        self.stack.addWidget(self.upload_page)

        self.preview_page = PreviewPage()
        self.stack.addWidget(self.preview_page)

        self.export_page = ExportPage()
        self.export_page.export_started.connect(self._on_export_started)
        self.export_page.export_finished.connect(self._on_export_finished)
        self.stack.addWidget(self.export_page)

        self.settings_page = SettingsPage()
        self.settings_page.theme_changed.connect(self._apply_theme)
        self.stack.addWidget(self.settings_page)

        content_layout.addWidget(self.stack)
        main_layout.addWidget(content_container, 1)

        # Overlay (on top of everything)
        self.progress_overlay = ProgressOverlay(central)
        self.progress_overlay.hide()

        # Toast notifications
        self.toast = Toast(central)

    def _switch_page(self, page_index: int):
        self.stack.setCurrentIndex(page_index)

    # ── OCR Processing ────────────────────────────────────────────────────

    def _start_ocr(self, image_paths: list):
        if not image_paths:
            return

        # Check OCR availability
        try:
            from ocr.engine import OCREngine
            engine = OCREngine()
            if not engine.is_available:
                QMessageBox.critical(
                    self, "OCR Not Available",
                    "EasyOCR is not installed.\n\n"
                    "Install it with:\n"
                    "pip install easyocr"
                )
                return
        except Exception as e:
            QMessageBox.critical(self, "OCR Error", str(e))
            return

        self.progress_overlay.show_progress("Initializing OCR engine...", 0)

        self._ocr_worker = OCRWorker(image_paths)
        self._ocr_worker.progress.connect(self._on_ocr_progress)
        self._ocr_worker.image_done.connect(self._on_image_done)
        self._ocr_worker.finished.connect(self._on_ocr_finished)
        self._ocr_worker.error.connect(self._on_ocr_error)
        self._ocr_worker.start()

    def _on_ocr_progress(self, percent: int, message: str):
        self.progress_overlay.update_progress(percent, message)

    def _on_image_done(self, index: int, status: str):
        self.progress_overlay.set_detail(f"Image {index + 1}: {status}")

    def _on_ocr_finished(self, df: pd.DataFrame):
        self.progress_overlay.hide_progress()
        self._current_df = df

        if df.empty:
            self.toast.show_message(
                "No data could be extracted from the images.",
                "warning", 5000
            )
            return

        # Load data into preview and export pages
        self.preview_page.set_data(df)
        self.export_page.set_data(df)

        # Switch to preview page
        self._switch_page(PAGE_PREVIEW)
        self.sidebar.set_active_page(PAGE_PREVIEW)

        self.toast.show_message(
            f"Extracted {len(df)} rows × {len(df.columns)} columns",
            "success", 4000
        )

    def _on_ocr_error(self, error: str):
        self.progress_overlay.hide_progress()
        QMessageBox.critical(self, "OCR Error", error)

    # ── Export ─────────────────────────────────────────────────────────────

    def _on_export_started(self):
        self.progress_overlay.show_progress("Exporting...", 50)

    def _on_export_finished(self, filepath: str):
        self.progress_overlay.hide_progress()
        self.toast.show_message(
            f"File saved: {os.path.basename(filepath)}",
            "success", 5000
        )

    # ── Theme ─────────────────────────────────────────────────────────────

    def _apply_theme(self, theme: str):
        from utils.helpers import get_resource_path
        qss_path = get_resource_path(os.path.join("assets", "style.qss"))

        if os.path.exists(qss_path):
            with open(qss_path, 'r') as f:
                stylesheet = f.read()

            if theme == "light":
                from utils.constants import LightTheme as T
            else:
                from utils.constants import DarkTheme as T

            # Replace color variables
            replacements = {
                "VAR_BG_PRIMARY": T.BG_PRIMARY,
                "VAR_BG_SECONDARY": T.BG_SECONDARY,
                "VAR_BG_TERTIARY": T.BG_TERTIARY,
                "VAR_BG_CARD": T.BG_CARD,
                "VAR_BG_HOVER": T.BG_HOVER,
                "VAR_BG_INPUT": T.BG_INPUT,
                "VAR_TEXT_PRIMARY": T.TEXT_PRIMARY,
                "VAR_TEXT_SECONDARY": T.TEXT_SECONDARY,
                "VAR_TEXT_MUTED": T.TEXT_MUTED,
                "VAR_ACCENT_BLUE": T.ACCENT_BLUE,
                "VAR_ACCENT_PURPLE": T.ACCENT_PURPLE,
                "VAR_ACCENT_GREEN": T.ACCENT_GREEN,
                "VAR_ACCENT_RED": T.ACCENT_RED,
                "VAR_BORDER": T.BORDER,
                "VAR_BORDER_ACTIVE": T.BORDER_ACTIVE,
                "VAR_SIDEBAR_BG": T.SIDEBAR_BG,
                "VAR_SIDEBAR_ACTIVE": T.SIDEBAR_ACTIVE,
                "VAR_SIDEBAR_HOVER": T.SIDEBAR_HOVER,
            }

            for var, val in replacements.items():
                stylesheet = stylesheet.replace(var, val)

            from PySide6.QtWidgets import QApplication
            QApplication.instance().setStyleSheet(stylesheet)

    # ── Session ───────────────────────────────────────────────────────────

    def _restore_state(self):
        geo = self.session.get_window_geometry()
        if geo:
            self.restoreGeometry(geo)

    def closeEvent(self, event):
        self.session.set_window_geometry(self.saveGeometry())
        if self._ocr_worker and self._ocr_worker.isRunning():
            self._ocr_worker.cancel()
            self._ocr_worker.wait(3000)
        event.accept()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.progress_overlay.setGeometry(self.centralWidget().rect())
