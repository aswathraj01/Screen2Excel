"""
Screen2Excel - Sidebar Navigation Widget
Animated sidebar with icon+text navigation items, active state highlighting,
and collapse/expand functionality.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame, QSizePolicy
)
from PySide6.QtCore import Signal, Qt, QPropertyAnimation, QEasingCurve, QSize, Property
from PySide6.QtGui import QFont, QIcon, QPainter, QColor

from utils.constants import (
    SIDEBAR_WIDTH_EXPANDED, SIDEBAR_WIDTH_COLLAPSED, ANIM_SIDEBAR,
    DarkTheme, PAGE_UPLOAD, PAGE_PREVIEW, PAGE_EXPORT, PAGE_SETTINGS
)


class SidebarButton(QPushButton):
    """A single navigation button in the sidebar."""

    def __init__(self, icon_char: str, text: str, page_index: int, parent=None):
        super().__init__(parent)
        self.icon_char = icon_char
        self.label_text = text
        self.page_index = page_index
        self._active = False

        self.setFixedHeight(48)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self.setText(f"  {icon_char}    {text}")
        self.setObjectName("sidebarButton")

    @property
    def active(self):
        return self._active

    @active.setter
    def active(self, value):
        self._active = value
        self.setChecked(value)
        self.setProperty("active", value)
        self.style().unpolish(self)
        self.style().polish(self)

    def set_collapsed(self, collapsed: bool):
        if collapsed:
            self.setText(f"  {self.icon_char}")
        else:
            self.setText(f"  {self.icon_char}    {self.label_text}")


class Sidebar(QWidget):
    """Animated sidebar navigation panel."""

    page_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._expanded = True
        self._width = SIDEBAR_WIDTH_EXPANDED

        self.setObjectName("sidebar")
        self.setFixedWidth(SIDEBAR_WIDTH_EXPANDED)
        self.setMinimumHeight(400)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 16, 8, 16)
        layout.setSpacing(4)

        # App logo/title
        self.title_label = QLabel("⚡ Screen2Excel")
        self.title_label.setObjectName("sidebarTitle")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = QFont()
        font.setPointSize(14)
        font.setBold(True)
        self.title_label.setFont(font)
        layout.addWidget(self.title_label)

        layout.addSpacing(24)

        # Navigation buttons
        self.buttons = []
        nav_items = [
            ("📤", "Upload", PAGE_UPLOAD),
            ("📊", "Preview", PAGE_PREVIEW),
            ("💾", "Export", PAGE_EXPORT),
            ("⚙️", "Settings", PAGE_SETTINGS),
        ]

        for icon, text, page in nav_items:
            btn = SidebarButton(icon, text, page)
            btn.clicked.connect(lambda checked, p=page: self._on_button_clicked(p))
            self.buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()

        # Collapse toggle
        self.toggle_btn = QPushButton("◀")
        self.toggle_btn.setObjectName("sidebarToggle")
        self.toggle_btn.setFixedHeight(36)
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.clicked.connect(self.toggle_collapse)
        layout.addWidget(self.toggle_btn)

        # Version label
        self.version_label = QLabel("v1.0.0")
        self.version_label.setObjectName("sidebarVersion")
        self.version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.version_label)

        # Set initial active
        self.set_active_page(PAGE_UPLOAD)

    def _on_button_clicked(self, page_index: int):
        self.set_active_page(page_index)
        self.page_changed.emit(page_index)

    def set_active_page(self, page_index: int):
        for btn in self.buttons:
            btn.active = (btn.page_index == page_index)

    def toggle_collapse(self):
        self._expanded = not self._expanded
        target = SIDEBAR_WIDTH_EXPANDED if self._expanded else SIDEBAR_WIDTH_COLLAPSED

        anim = QPropertyAnimation(self, b"fixedWidth")
        anim.setDuration(ANIM_SIDEBAR)
        anim.setStartValue(self.width())
        anim.setEndValue(target)
        anim.setEasingCurve(QEasingCurve.Type.InOutCubic)
        anim.start()
        self._anim = anim  # prevent GC

        for btn in self.buttons:
            btn.set_collapsed(not self._expanded)

        self.toggle_btn.setText("▶" if not self._expanded else "◀")
        self.title_label.setVisible(self._expanded)
        self.version_label.setVisible(self._expanded)

    def get_fixedWidth(self):
        return self.width()

    def set_fixedWidth(self, w):
        self.setFixedWidth(w)

    fixedWidth = Property(int, get_fixedWidth, set_fixedWidth)
