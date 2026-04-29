"""
Screen2Excel - Export Page
Column selection with checkboxes, rename fields, format toggle, and export controls.
"""

import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QCheckBox, QLineEdit, QComboBox, QFileDialog, QScrollArea,
    QFrame, QGridLayout, QGroupBox, QMessageBox
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont
import pandas as pd

from utils.threads import ExportWorker


class ColumnSelector(QFrame):
    """Single column selector with checkbox and rename field."""

    def __init__(self, col_name: str, parent=None):
        super().__init__(parent)
        self.setObjectName("columnSelector")
        self.original_name = col_name

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)

        self.checkbox = QCheckBox()
        self.checkbox.setChecked(True)
        layout.addWidget(self.checkbox)

        self.name_input = QLineEdit(col_name)
        self.name_input.setObjectName("columnName")
        self.name_input.setFixedHeight(30)
        layout.addWidget(self.name_input, 1)

    @property
    def is_selected(self):
        return self.checkbox.isChecked()

    @property
    def display_name(self):
        return self.name_input.text().strip() or self.original_name


class ExportPage(QWidget):
    """Page for selecting columns and exporting data."""

    export_started = Signal()
    export_finished = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.dataframe = pd.DataFrame()
        self.column_selectors = []
        self._worker = None
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # Header
        header = QLabel("💾  Export Data")
        header.setObjectName("pageHeader")
        f = QFont()
        f.setPointSize(22)
        f.setBold(True)
        header.setFont(f)
        layout.addWidget(header)

        desc = QLabel("Select columns to include, rename if needed, and export to Excel or CSV.")
        desc.setObjectName("pageDescription")
        layout.addWidget(desc)

        # Summary panel
        summary_frame = QFrame()
        summary_frame.setObjectName("summaryPanel")
        s_layout = QHBoxLayout(summary_frame)

        self.total_rows_label = QLabel("📊 Total Rows: 0")
        self.total_rows_label.setObjectName("summaryItem")
        s_layout.addWidget(self.total_rows_label)

        self.total_cols_label = QLabel("📋 Columns: 0")
        self.total_cols_label.setObjectName("summaryItem")
        s_layout.addWidget(self.total_cols_label)

        self.selected_label = QLabel("✅ Selected: 0")
        self.selected_label.setObjectName("summaryItem")
        s_layout.addWidget(self.selected_label)

        s_layout.addStretch()
        layout.addWidget(summary_frame)

        # Column selection area
        col_header_layout = QHBoxLayout()
        col_header = QLabel("Select Columns to Export:")
        col_header.setObjectName("sectionHeader")
        cf = QFont()
        cf.setPointSize(14)
        cf.setBold(True)
        col_header.setFont(cf)
        col_header_layout.addWidget(col_header)

        col_header_layout.addStretch()

        self.select_all_btn = QPushButton("Select All")
        self.select_all_btn.setObjectName("linkButton")
        self.select_all_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.select_all_btn.clicked.connect(self._select_all)
        col_header_layout.addWidget(self.select_all_btn)

        self.deselect_all_btn = QPushButton("Deselect All")
        self.deselect_all_btn.setObjectName("linkButton")
        self.deselect_all_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.deselect_all_btn.clicked.connect(self._deselect_all)
        col_header_layout.addWidget(self.deselect_all_btn)

        layout.addLayout(col_header_layout)

        # Scrollable column list
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(300)
        self.col_container = QWidget()
        self.col_layout = QVBoxLayout(self.col_container)
        self.col_layout.setSpacing(4)
        self.col_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(self.col_container)
        layout.addWidget(scroll)

        # Export options
        opts = QHBoxLayout()

        fmt_label = QLabel("Format:")
        fmt_label.setObjectName("optionLabel")
        opts.addWidget(fmt_label)

        self.format_combo = QComboBox()
        self.format_combo.setObjectName("formatCombo")
        self.format_combo.addItems(["Excel (.xlsx)", "CSV (.csv)"])
        self.format_combo.setFixedHeight(36)
        self.format_combo.setFixedWidth(180)
        opts.addWidget(self.format_combo)

        opts.addStretch()
        layout.addLayout(opts)

        layout.addStretch()

        # Export button
        self.export_btn = QPushButton("  📥  Export File")
        self.export_btn.setObjectName("accentButton")
        self.export_btn.setFixedHeight(50)
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        ef = QFont()
        ef.setPointSize(14)
        ef.setBold(True)
        self.export_btn.setFont(ef)
        self.export_btn.clicked.connect(self._export)
        self.export_btn.setEnabled(False)
        layout.addWidget(self.export_btn)

    def set_data(self, df: pd.DataFrame):
        """Load DataFrame and build column selectors."""
        self.dataframe = df.copy()
        self._build_column_selectors()
        self._update_summary()
        self.export_btn.setEnabled(not df.empty)

    def _build_column_selectors(self):
        # Clear existing
        for s in self.column_selectors:
            s.deleteLater()
        self.column_selectors.clear()

        while self.col_layout.count():
            item = self.col_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for col in self.dataframe.columns:
            sel = ColumnSelector(str(col))
            sel.checkbox.stateChanged.connect(self._update_summary)
            self.column_selectors.append(sel)
            self.col_layout.addWidget(sel)

    def _update_summary(self):
        selected = sum(1 for s in self.column_selectors if s.is_selected)
        self.total_rows_label.setText(f"📊 Total Rows: {len(self.dataframe)}")
        self.total_cols_label.setText(f"📋 Columns: {len(self.dataframe.columns)}")
        self.selected_label.setText(f"✅ Selected: {selected}")

    def _select_all(self):
        for s in self.column_selectors:
            s.checkbox.setChecked(True)

    def _deselect_all(self):
        for s in self.column_selectors:
            s.checkbox.setChecked(False)

    def _export(self):
        selected = [(s.original_name, s.display_name) for s in self.column_selectors if s.is_selected]
        if not selected:
            QMessageBox.warning(self, "No Columns", "Please select at least one column to export.")
            return

        fmt = "xlsx" if self.format_combo.currentIndex() == 0 else "csv"
        ext = ".xlsx" if fmt == "xlsx" else ".csv"
        filter_str = "Excel Files (*.xlsx)" if fmt == "xlsx" else "CSV Files (*.csv)"

        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save Export", f"extracted_data{ext}", filter_str
        )
        if not filepath:
            return

        # Rename columns
        original_cols = [s[0] for s in selected]
        new_names = {s[0]: s[1] for s in selected}
        df_export = self.dataframe[original_cols].copy()
        df_export.rename(columns=new_names, inplace=True)

        self.export_started.emit()
        self._worker = ExportWorker(df_export, filepath, list(df_export.columns), fmt)
        self._worker.finished.connect(self._on_export_done)
        self._worker.error.connect(self._on_export_error)
        self._worker.start()

    def _on_export_done(self, filepath: str):
        self.export_finished.emit(filepath)

    def _on_export_error(self, error: str):
        QMessageBox.critical(self, "Export Failed", f"Export failed:\n{error}")
