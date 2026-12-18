"""
Screen2Excel - Data Cleaner
Methods for cleaning extracted tabular data: deduplication, empty row removal,
OCR error correction, and whitespace normalization.
"""

import re
import logging
from typing import List
import pandas as pd

logger = logging.getLogger(__name__)


class DataCleaner:
    """
    Cleans and normalizes extracted DataFrames.
    """

    def remove_empty_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove rows where all cells are empty or whitespace-only.
        """
        if df.empty:
            return df

        mask = df.apply(
            lambda row: any(
                str(val).strip() != '' for val in row if pd.notna(val)
            ),
            axis=1
        )
        removed = len(df) - mask.sum()
        if removed > 0:
            logger.info(f"Removed {removed} empty rows")
        return df[mask].reset_index(drop=True)

    def detect_duplicates(self, df: pd.DataFrame) -> List[int]:
        """
        Detect duplicate rows and return their indices.
        
        Returns:
            List of row indices that are duplicates.
        """
        if df.empty:
            return []

        duplicated = df.duplicated(keep='first')
        indices = df.index[duplicated].tolist()
        if indices:
            logger.info(f"Detected {len(indices)} duplicate rows")
        return indices

    def remove_duplicates(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove exact duplicate rows, keeping the first occurrence.
        """
        if df.empty:
            return df

        before = len(df)
        df = df.drop_duplicates(keep='first').reset_index(drop=True)
        removed = before - len(df)
        if removed > 0:
            logger.info(f"Removed {removed} duplicate rows")
        return df

    def fix_common_ocr_errors(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Fix common OCR character-level errors across all cells.
        """
        if df.empty:
            return df

        for col in df.columns:
            df[col] = df[col].apply(lambda x: self._fix_cell(x) if pd.notna(x) else x)

        return df

    def strip_whitespace(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Strip leading/trailing whitespace and normalize internal whitespace.
        """
        if df.empty:
            return df

        for col in df.columns:
            df[col] = df[col].apply(
                lambda x: re.sub(r'\s+', ' ', str(x)).strip() if pd.notna(x) else x
            )

        # Also clean column names
        df.columns = [re.sub(r'\s+', ' ', str(c)).strip() for c in df.columns]

        return df

    def remove_artifact_rows(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Remove rows that appear to be OCR artifacts (mostly special characters).
        """
        if df.empty:
            return df

        def is_artifact_row(row):
            text = ' '.join(str(val) for val in row if pd.notna(val))
            if not text.strip():
                return True
            # If more than 60% special characters, it's likely an artifact
            special = sum(1 for c in text if not c.isalnum() and not c.isspace())
            total = len(text.replace(' ', ''))
            if total > 0 and special / total > 0.6:
                return True
            return False

        mask = ~df.apply(is_artifact_row, axis=1)
        removed = len(df) - mask.sum()
        if removed > 0:
            logger.info(f"Removed {removed} artifact rows")
        return df[mask].reset_index(drop=True)

    def normalize_numbers(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Attempt to normalize numeric columns (convert string numbers to proper format).
        """
        if df.empty:
            return df

        for col in df.columns:
            # Check if the column is mostly numeric
            numeric_count = df[col].apply(self._is_numeric).sum()
            if numeric_count > len(df) * 0.7:
                df[col] = df[col].apply(self._normalize_number)

        return df

    def _fix_cell(self, value) -> str:
        """Fix common OCR errors in a single cell."""
        text = str(value)
        
        # Remove leading/trailing artifact characters
        text = re.sub(r'^[|\\/_~]+', '', text)
        text = re.sub(r'[|\\/_~]+$', '', text)
        
        return text.strip()

    def _is_numeric(self, value) -> bool:
        """Check if a value is numeric."""
        if pd.isna(value):
            return False
        text = str(value).strip().replace(',', '').replace('$', '').replace('%', '')
        try:
            float(text)
            return True
        except ValueError:
            return False

    def _normalize_number(self, value) -> str:
        """Normalize a numeric string."""
        if pd.isna(value):
            return value
        text = str(value).strip()
        # Replace O with 0, l with 1 in numeric context
        cleaned = text.replace('O', '0').replace('o', '0').replace('l', '1')
        return cleaned if self._is_numeric(cleaned) else text
