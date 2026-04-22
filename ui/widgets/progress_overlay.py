"""
Screen2Excel - Progress Overlay Widget
Semi-transparent overlay with animated spinner and progress bar for OCR processing.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QProgressBar, QGraphicsOpacityEffect
)
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QPainter, QColor


class ProgressOverlay(QWidget):
    """Full-screen semi-transparent overlay with progress indicator."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("progressOverlay")
        self.hide()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Spinner emoji (animated via timer)
        self.spinner = QLabel("⏳")
        self.spinner.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.spinner.setStyleSheet("font-size: 48px; background: transparent;")
        layout.addWidget(self.spinner)

        self._spinner_frames = ["⏳", "⌛", "⏳", "⌛"]
        self._spinner_idx = 0
        self._spinner_timer = QTimer(self)
        self._spinner_timer.timeout.connect(self._animate_spinner)

        # Status text
        self.status_label = QLabel("Processing...")
        self.status_label.setObjectName("overlayStatus")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        f = QFont()
        f.setPointSize(16)
        f.setBold(True)
        self.status_label.setFont(f)
        layout.addWidget(self.status_label)

        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setObjectName("overlayProgress")
        self.progress_bar.setFixedWidth(400)
        self.progress_bar.setFixedHeight(8)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        layout.addWidget(self.progress_bar, alignment=Qt.AlignmentFlag.AlignCenter)

        # Detail text
        self.detail_label = QLabel("")
        self.detail_label.setObjectName("overlayDetail")
        self.detail_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.detail_label)

    def show_progress(self, message: str = "Processing...", progress: int = 0):
        """Show the overlay with a message and progress value."""
        self.status_label.setText(message)
        self.progress_bar.setValue(progress)
        if not self.isVisible():
            self.show()
            self.raise_()
            self._spinner_timer.start(500)

    def update_progress(self, progress: int, message: str = ""):
        """Update progress value and optional message."""
        self.progress_bar.setValue(progress)
        if message:
            self.status_label.setText(message)

    def set_detail(self, detail: str):
        """Set detail text below progress bar."""
        self.detail_label.setText(detail)

    def hide_progress(self):
        """Hide the overlay."""
        self._spinner_timer.stop()
        self.hide()

    def _animate_spinner(self):
        self._spinner_idx = (self._spinner_idx + 1) % len(self._spinner_frames)
        self.spinner.setText(self._spinner_frames[self._spinner_idx])

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(0, 0, 0, 180))
        super().paintEvent(event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.parent():
            self.setGeometry(self.parent().rect())
