"""
Screen2Excel - CSV Exporter
Export DataFrames to CSV files with UTF-8 BOM encoding.
"""

import logging
import pandas as pd

logger = logging.getLogger(__name__)


def _spreadsheet_text(value):
    """Prefix risky textual cells for spreadsheet imports; keep typed numbers unchanged."""
    if not isinstance(value, str) or not value:
        return value
    if value[0] in "\t\r\n" or value.lstrip().startswith(
        ("=", "+", "-", "@", "＝", "＋", "－", "＠")
    ):
        return "'" + value
    return value


class CSVExporter:
    """Exports DataFrames to CSV files."""

    def export(self, df: pd.DataFrame, filepath: str) -> None:
        if df.empty:
            raise ValueError("Cannot export an empty DataFrame.")
        try:
            # Apply the same conservative rule to headers and body without mutating input.
            safe_df = df.map(_spreadsheet_text)
            safe_df.columns = [_spreadsheet_text(str(name)) for name in df.columns]
            safe_df.to_csv(filepath, index=False, encoding='utf-8-sig', lineterminator='\r\n')
            logger.info(f"CSV exported: {filepath} ({len(df)} rows)")
        except Exception as e:
            logger.error(f"CSV export failed: {e}")
            raise
