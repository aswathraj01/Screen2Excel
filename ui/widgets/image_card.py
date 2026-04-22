"""
Screen2Excel - Image Card Widget
Thumbnail card displaying uploaded image with index badge, filename, delete button,
and blur warning indicator.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy
)
from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtGui import QPixmap, QFont

from utils.constants import CARD_WIDTH, CARD_HEIGHT


class ImageCard(QWidget):
    """Thumbnail card for an uploaded screenshot image."""

    delete_clicked = Signal(int)  # Emits card index
    clicked = Signal(int)

    def __init__(self, index: int, filepath: str, thumbnail: QPixmap = None,
                 is_blurry: bool = False, parent=None):
        super().__init__(parent)
        self.index = index
        self.filepath = filepath
        self.is_blurry = is_blurry

        self.setObjectName("imageCard")
        self.setFixedSize(CARD_WIDTH, CARD_HEIGHT)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(4)

        # Top bar: index badge + delete button
        top_bar = QHBoxLayout()
        self.index_label = QLabel(f" {index + 1} ")
        self.index_label.setObjectName("cardIndex")
        self.index_label.setFixedSize(28, 22)
        self.index_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_bar.addWidget(self.index_label)

        if is_blurry:
            blur_label = QLabel("⚠️")
            blur_label.setToolTip("Image appears blurry — OCR accuracy may be reduced")
            blur_label.setFixedSize(22, 22)
            top_bar.addWidget(blur_label)

        top_bar.addStretch()

        del_btn = QPushButton("✕")
        del_btn.setObjectName("cardDelete")
        del_btn.setFixedSize(24, 24)
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.setToolTip("Remove this image")
        del_btn.clicked.connect(lambda: self.delete_clicked.emit(self.index))
        top_bar.addWidget(del_btn)

        layout.addLayout(top_bar)

        # Thumbnail
        self.thumb_label = QLabel()
        self.thumb_label.setObjectName("cardThumbnail")
        self.thumb_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.thumb_label.setMinimumHeight(100)

        if thumbnail and not thumbnail.isNull():
            scaled = thumbnail.scaled(
                CARD_WIDTH - 20, 110,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )
            self.thumb_label.setPixmap(scaled)
        else:
            self.thumb_label.setText("🖼️")
            self.thumb_label.setStyleSheet("font-size: 36px;")

        layout.addWidget(self.thumb_label)

        # Filename
        import os
        filename = os.path.basename(filepath)
        if len(filename) > 22:
            filename = filename[:19] + "..."
        self.name_label = QLabel(filename)
        self.name_label.setObjectName("cardFilename")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setToolTip(os.path.basename(filepath))
        layout.addWidget(self.name_label)

    def update_index(self, new_index: int):
        """Update the card index (after reorder)."""
        self.index = new_index
        self.index_label.setText(f" {new_index + 1} ")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.index)
        super().mousePressEvent(event)
