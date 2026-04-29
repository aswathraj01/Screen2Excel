"""
Screen2Excel - Preview Page
Editable data table with search, column selection, cell editing,
add/delete rows, and duplicate detection.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QLineEdit, QHeaderView,
    QMenu, QMessageBox, QAbstractItemView, QCheckBox
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont, QColor, QAction
import pandas as pd

from core.data_cleaner import DataCleaner


class PreviewPage(QWidget):
    """Page for previewing and editing extracted data."""

    data_updated = Signal(pd.DataFrame)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.dataframe = pd.DataFrame()
        self.cleaner = DataCleaner()
        self._column_visible = {}
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        # Header
        header = QLabel("📊  Data Preview")
        header.setObjectName("pageHeader")
        f = QFont()
        f.setPointSize(22)
        f.setBold(True)
        header.setFont(f)
        layout.addWidget(header)

        # Toolbar
        toolbar = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchInput")
        self.search_input.setPlaceholderText("🔍  Search data...")
        self.search_input.setFixedHeight(36)
        self.search_input.textChanged.connect(self._filter_table)
        toolbar.addWidget(self.search_input, 1)

        self.add_row_btn = QPushButton("  ➕ Add Row")
        self.add_row_btn.setObjectName("secondaryButton")
        self.add_row_btn.setFixedHeight(36)
        self.add_row_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_row_btn.clicked.connect(self._add_row)
        toolbar.addWidget(self.add_row_btn)

        self.del_row_btn = QPushButton("  🗑️ Delete Row")
        self.del_row_btn.setObjectName("secondaryButton")
        self.del_row_btn.setFixedHeight(36)
        self.del_row_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.del_row_btn.clicked.connect(self._delete_selected_rows)
        toolbar.addWidget(self.del_row_btn)

        self.dup_btn = QPushButton("  🔍 Find Duplicates")
        self.dup_btn.setObjectName("secondaryButton")
        self.dup_btn.setFixedHeight(36)
        self.dup_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.dup_btn.clicked.connect(self._highlight_duplicates)
        toolbar.addWidget(self.dup_btn)

        self.remove_dup_btn = QPushButton("  ✂️ Remove Duplicates")
        self.remove_dup_btn.setObjectName("secondaryButton")
        self.remove_dup_btn.setFixedHeight(36)
        self.remove_dup_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.remove_dup_btn.clicked.connect(self._remove_duplicates)
        toolbar.addWidget(self.remove_dup_btn)

        layout.addLayout(toolbar)

        # Stats bar
        stats = QHBoxLayout()
        self.row_count_label = QLabel("Rows: 0")
        self.row_count_label.setObjectName("statsLabel")
        stats.addWidget(self.row_count_label)

        self.col_count_label = QLabel("Columns: 0")
        self.col_count_label.setObjectName("statsLabel")
        stats.addWidget(self.col_count_label)

        stats.addStretch()

        self.edit_hint = QLabel("💡 Double-click cells to edit • Double-click headers to rename")
        self.edit_hint.setObjectName("hintLabel")
        stats.addWidget(self.edit_hint)

        layout.addLayout(stats)

        # Table
        self.table = QTableWidget()
        self.table.setObjectName("dataTable")
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self._context_menu)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().sectionDoubleClicked.connect(self._rename_column)
        self.table.cellChanged.connect(self._on_cell_changed)
        layout.addWidget(self.table, 1)

    def set_data(self, df: pd.DataFrame):
        """Load a DataFrame into the preview table."""
        self.dataframe = df.copy()
        self._column_visible = {col: True for col in df.columns}
        self._populate_table()

    def _populate_table(self):
        """Fill the QTableWidget from the current DataFrame."""
        self.table.blockSignals(True)

        visible_cols = [c for c in self.dataframe.columns if self._column_visible.get(c, True)]
        df = self.dataframe[visible_cols]

        self.table.setRowCount(len(df))
        self.table.setColumnCount(len(df.columns))
        self.table.setHorizontalHeaderLabels([str(c) for c in df.columns])

        for r in range(len(df)):
            for c in range(len(df.columns)):
                val = df.iloc[r, c]
                item = QTableWidgetItem(str(val) if pd.notna(val) else "")
                self.table.setItem(r, c, item)

        self.row_count_label.setText(f"Rows: {len(df)}")
        self.col_count_label.setText(f"Columns: {len(df.columns)}")

        self.table.blockSignals(False)

    def _filter_table(self, text: str):
        """Filter visible rows based on search text."""
        text = text.lower()
        for r in range(self.table.rowCount()):
            match = False
            if not text:
                match = True
            else:
                for c in range(self.table.columnCount()):
                    item = self.table.item(r, c)
                    if item and text in item.text().lower():
                        match = True
                        break
            self.table.setRowHidden(r, not match)

    def _add_row(self):
        """Add an empty row at the bottom."""
        row = self.table.rowCount()
        self.table.insertRow(row)
        for c in range(self.table.columnCount()):
            self.table.setItem(row, c, QTableWidgetItem(""))
        self._sync_dataframe()

    def _delete_selected_rows(self):
        """Delete selected rows."""
        rows = set(idx.row() for idx in self.table.selectedIndexes())
        if not rows:
            return
        for r in sorted(rows, reverse=True):
            self.table.removeRow(r)
        self._sync_dataframe()

    def _rename_column(self, col_index: int):
        """Rename a column header via inline edit."""
        from PySide6.QtWidgets import QInputDialog
        current = self.table.horizontalHeaderItem(col_index)
        current_name = current.text() if current else f"Column_{col_index+1}"

        new_name, ok = QInputDialog.getText(
            self, "Rename Column", f"Enter new name for '{current_name}':",
            text=current_name
        )
        if ok and new_name.strip():
            self.table.setHorizontalHeaderItem(col_index, QTableWidgetItem(new_name.strip()))
            self._sync_dataframe()

    def _highlight_duplicates(self):
        """Highlight duplicate rows in the table."""
        self._sync_dataframe()
        dup_indices = self.cleaner.detect_duplicates(self.dataframe)
        
        # Reset all backgrounds
        for r in range(self.table.rowCount()):
            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                if item:
                    item.setBackground(QColor("transparent"))

        # Highlight duplicates
        for idx in dup_indices:
            for c in range(self.table.columnCount()):
                item = self.table.item(idx, c)
                if item:
                    item.setBackground(QColor(248, 81, 73, 60))

        if dup_indices:
            QMessageBox.information(self, "Duplicates Found",
                                    f"Found {len(dup_indices)} duplicate rows (highlighted in red).")
        else:
            QMessageBox.information(self, "No Duplicates", "No duplicate rows found.")

    def _remove_duplicates(self):
        """Remove duplicate rows."""
        self._sync_dataframe()
        before = len(self.dataframe)
        self.dataframe = self.cleaner.remove_duplicates(self.dataframe)
        removed = before - len(self.dataframe)
        self._populate_table()
        if removed > 0:
            QMessageBox.information(self, "Duplicates Removed", f"Removed {removed} duplicate rows.")

    def _context_menu(self, position):
        """Right-click context menu."""
        menu = QMenu(self)
        add_action = QAction("Add Row", self)
        add_action.triggered.connect(self._add_row)
        menu.addAction(add_action)

        del_action = QAction("Delete Selected Rows", self)
        del_action.triggered.connect(self._delete_selected_rows)
        menu.addAction(del_action)

        menu.exec(self.table.mapToGlobal(position))

    def _on_cell_changed(self, row, col):
        """Sync cell edit back to DataFrame."""
        pass  # Will sync on demand

    def _sync_dataframe(self):
        """Rebuild DataFrame from current table state."""
        rows = []
        headers = []
        for c in range(self.table.columnCount()):
            h = self.table.horizontalHeaderItem(c)
            headers.append(h.text() if h else f"Column_{c+1}")

        for r in range(self.table.rowCount()):
            row_data = []
            for c in range(self.table.columnCount()):
                item = self.table.item(r, c)
                row_data.append(item.text() if item else "")
            rows.append(row_data)

        self.dataframe = pd.DataFrame(rows, columns=headers)
        self.row_count_label.setText(f"Rows: {len(self.dataframe)}")
        self.data_updated.emit(self.dataframe)

    def get_dataframe(self) -> pd.DataFrame:
        """Get the current DataFrame (synced from table)."""
        self._sync_dataframe()
        return self.dataframe.copy()

    def get_columns(self) -> list:
        """Get list of current column names."""
        self._sync_dataframe()
        return list(self.dataframe.columns)
