"""
Screen2Excel - Toast Notification Widget
Slide-in notifications for success, warning, error, and info messages.
Auto-dismiss after configurable timeout.
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, Property, QPoint
from PySide6.QtGui import QFont


class Toast(QWidget):
    """Slide-in notification toast."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("toast")
        self.setFixedHeight(50)
        self.setMinimumWidth(300)
        self.setMaximumWidth(500)
        self.hide()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 8, 16, 8)

        self.icon_label = QLabel("ℹ️")
        self.icon_label.setFixedWidth(24)
        self.icon_label.setStyleSheet("background: transparent; border: none;")
        layout.addWidget(self.icon_label)

        self.message_label = QLabel("")
        self.message_label.setObjectName("toastMessage")
        f = QFont()
        f.setPointSize(12)
        self.message_label.setFont(f)
        layout.addWidget(self.message_label, 1)

        close_btn = QPushButton("✕")
        close_btn.setObjectName("toastClose")
        close_btn.setFixedSize(24, 24)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.dismiss)
        layout.addWidget(close_btn)

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.dismiss)

    def show_message(self, message: str, msg_type: str = "info", duration: int = 3000):
        """
        Show a toast notification.
        
        Args:
            message: Message text.
            msg_type: 'success', 'warning', 'error', or 'info'.
            duration: Auto-dismiss time in milliseconds (0 = no auto-dismiss).
        """
        icons = {"success": "✅", "warning": "⚠️", "error": "❌", "info": "ℹ️"}
        colors = {
            "success": "#3fb950", "warning": "#d29922",
            "error": "#f85149", "info": "#58a6ff"
        }

        self.icon_label.setText(icons.get(msg_type, "ℹ️"))
        self.message_label.setText(message)

        color = colors.get(msg_type, "#58a6ff")
        self.setStyleSheet(
            f"#toast {{ background: #161b22; border: 1px solid {color}; "
            f"border-left: 4px solid {color}; border-radius: 8px; }}"
        )

        self._position_toast()
        self.show()
        self.raise_()

        if duration > 0:
            self._timer.start(duration)

    def dismiss(self):
        """Hide the toast."""
        self._timer.stop()
        self.hide()

    def _position_toast(self):
        """Position toast at bottom-right of parent."""
        if self.parent():
            parent_rect = self.parent().rect()
            x = parent_rect.width() - self.width() - 20
            y = parent_rect.height() - self.height() - 20
            self.move(x, y)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._position_toast()
