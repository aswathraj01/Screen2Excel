"""
Screen2Excel - CSV Exporter
Export DataFrames to CSV files with UTF-8 BOM encoding.
"""

import logging
import pandas as pd

logger = logging.getLogger(__name__)


class CSVExporter:
    """Exports DataFrames to CSV files."""

    def export(self, df: pd.DataFrame, filepath: str) -> None:
        if df.empty:
            raise ValueError("Cannot export an empty DataFrame.")
        try:
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            logger.info(f"CSV exported: {filepath} ({len(df)} rows)")
        except Exception as e:
            logger.error(f"CSV export failed: {e}")
            raise
