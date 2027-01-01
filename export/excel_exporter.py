"""
Screen2Excel - Excel Exporter
Export DataFrames to styled .xlsx files.
"""

import logging
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
from utils.constants import EXCEL_HEADER_COLOR, EXCEL_HEADER_FONT_COLOR, EXCEL_ACCENT_COLOR

logger = logging.getLogger(__name__)


class ExcelExporter:
    """Exports DataFrames to professionally styled Excel files."""

    def export(self, df: pd.DataFrame, filepath: str, sheet_name: str = "Extracted Data") -> None:
        if df.empty:
            raise ValueError("Cannot export an empty DataFrame.")
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = sheet_name[:31]

            hdr_font = Font(name='Calibri', bold=True, color=EXCEL_HEADER_FONT_COLOR, size=11)
            hdr_fill = PatternFill(start_color=EXCEL_HEADER_COLOR, end_color=EXCEL_HEADER_COLOR, fill_type='solid')
            hdr_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
            hdr_border = Border(bottom=Side(style='medium', color=EXCEL_ACCENT_COLOR))

            cell_font = Font(name='Calibri', size=10, color='333333')
            cell_align = Alignment(vertical='center')
            cell_border = Border(bottom=Side(style='hair', color='d0d7de'))
            alt_fill = PatternFill(start_color='f6f8fa', end_color='f6f8fa', fill_type='solid')

            for ci, cn in enumerate(df.columns, 1):
                c = ws.cell(row=1, column=ci, value=str(cn))
                # OCR and user-entered labels are text, not spreadsheet formulas.
                c.data_type = 's'
                c.font, c.fill, c.alignment, c.border = hdr_font, hdr_fill, hdr_align, hdr_border

            for ri, row in enumerate(df.itertuples(index=False), 2):
                for ci, val in enumerate(row, 1):
                    c = ws.cell(row=ri, column=ci, value=val)
                    if isinstance(val, str):
                        # Preserve literal text, including formula-like or error-like strings.
                        c.data_type = 's'
                    c.font, c.alignment, c.border = cell_font, cell_align, cell_border
                    if ri % 2 == 0:
                        c.fill = alt_fill

            for ci in range(1, len(df.columns) + 1):
                ml = len(str(df.columns[ci - 1]))
                for ri in range(2, min(len(df) + 2, 102)):
                    v = ws.cell(row=ri, column=ci).value
                    if v:
                        ml = max(ml, len(str(v)))
                ws.column_dimensions[get_column_letter(ci)].width = min(ml + 4, 50)

            ws.freeze_panes = 'A2'
            ws.row_dimensions[1].height = 28
            ws.auto_filter.ref = ws.dimensions
            wb.save(filepath)
            logger.info(f"Excel exported: {filepath} ({len(df)} rows)")
        except Exception as e:
            logger.error(f"Excel export failed: {e}")
            raise
