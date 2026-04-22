"""
Screen2Excel - Upload Page
Screenshot upload interface with drag-and-drop zone, file browser,
thumbnail grid with reorder/delete, and OCR trigger button.
"""

import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QFileDialog, QScrollArea, QFrame, QGridLayout, QSizePolicy
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont, QPixmap

from ui.widgets.drop_zone import DropZone
from ui.widgets.image_card import ImageCard
from core.image_analyzer import ImageAnalyzer
from utils.constants import IMAGE_FILTER, SUPPORTED_EXTENSIONS


class UploadPage(QWidget):
    """Page for uploading and managing screenshot images."""

    start_ocr = Signal(list)  # Emits list of image paths

    def __init__(self, parent=None):
        super().__init__(parent)
        self.image_paths = []
        self.image_cards = []
        self.analyzer = ImageAnalyzer()

        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header
        header = QLabel("📤  Upload Screenshots")
        header.setObjectName("pageHeader")
        f = QFont()
        f.setPointSize(22)
        f.setBold(True)
        header.setFont(f)
        layout.addWidget(header)

        desc = QLabel("Upload screenshots containing tabular data. Supports PNG, JPG, BMP, TIFF, WebP.")
        desc.setObjectName("pageDescription")
        layout.addWidget(desc)

        # Drop zone
        self.drop_zone = DropZone()
        self.drop_zone.files_dropped.connect(self.add_images)
        layout.addWidget(self.drop_zone)

        # Button bar
        btn_bar = QHBoxLayout()

        self.browse_btn = QPushButton("  📂  Browse Files")
        self.browse_btn.setObjectName("primaryButton")
        self.browse_btn.setFixedHeight(42)
        self.browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.browse_btn.clicked.connect(self._browse_files)
        btn_bar.addWidget(self.browse_btn)

        self.clear_btn = QPushButton("  🗑️  Clear All")
        self.clear_btn.setObjectName("secondaryButton")
        self.clear_btn.setFixedHeight(42)
        self.clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_btn.clicked.connect(self.clear_all)
        self.clear_btn.setEnabled(False)
        btn_bar.addWidget(self.clear_btn)

        btn_bar.addStretch()

        self.count_label = QLabel("0 images")
        self.count_label.setObjectName("imageCount")
        btn_bar.addWidget(self.count_label)

        layout.addLayout(btn_bar)

        # Scrollable thumbnail grid
        scroll = QScrollArea()
        scroll.setObjectName("imageGrid")
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.grid_container = QWidget()
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setSpacing(12)
        self.grid_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        scroll.setWidget(self.grid_container)
        layout.addWidget(scroll, 1)

        # Start OCR button
        self.ocr_btn = QPushButton("  🚀  Start OCR Extraction")
        self.ocr_btn.setObjectName("accentButton")
        self.ocr_btn.setFixedHeight(50)
        self.ocr_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        oc_font = QFont()
        oc_font.setPointSize(14)
        oc_font.setBold(True)
        self.ocr_btn.setFont(oc_font)
        self.ocr_btn.clicked.connect(self._start_ocr)
        self.ocr_btn.setEnabled(False)
        layout.addWidget(self.ocr_btn)

    def _browse_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self, "Select Screenshots", "",
            IMAGE_FILTER
        )
        if files:
            self.add_images(files)

    def add_images(self, file_paths: list):
        """Add images to the upload list."""
        for fp in file_paths:
            if fp not in self.image_paths:
                self.image_paths.append(fp)

        self._rebuild_grid()
        self._update_ui_state()

    def _rebuild_grid(self):
        """Rebuild the thumbnail grid from current image_paths."""
        # Clear existing cards
        for card in self.image_cards:
            card.deleteLater()
        self.image_cards.clear()

        # Clear layout
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        cols = max(1, (self.width() - 80) // 195)

        for i, path in enumerate(self.image_paths):
            thumb = self.analyzer.get_thumbnail(path, 160)
            info = self.analyzer.get_image_info(path)

            card = ImageCard(
                index=i,
                filepath=path,
                thumbnail=thumb,
                is_blurry=info.get('is_blurry', False)
            )
            card.delete_clicked.connect(self._remove_image)
            self.image_cards.append(card)
            self.grid_layout.addWidget(card, i // cols, i % cols)

    def _remove_image(self, index: int):
        """Remove an image by its index."""
        if 0 <= index < len(self.image_paths):
            self.image_paths.pop(index)
            self._rebuild_grid()
            self._update_ui_state()

    def clear_all(self):
        """Remove all images."""
        self.image_paths.clear()
        self._rebuild_grid()
        self._update_ui_state()

    def _update_ui_state(self):
        count = len(self.image_paths)
        self.count_label.setText(f"{count} image{'s' if count != 1 else ''}")
        self.ocr_btn.setEnabled(count > 0)
        self.clear_btn.setEnabled(count > 0)

    def _start_ocr(self):
        if self.image_paths:
            self.start_ocr.emit(list(self.image_paths))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.image_paths:
            self._rebuild_grid()

    def get_image_paths(self) -> list:
        return list(self.image_paths)
