"""
Screen2Excel - Table Parser
Parses PPStructure output (HTML tables and text blocks) into Pandas DataFrames.
Handles header detection, column alignment, and multi-table merging.
"""

import re
import logging
from typing import List, Optional
import pandas as pd

logger = logging.getLogger(__name__)


class TableParser:
    """
    Parse OCR results into structured DataFrames.
    Supports HTML table parsing (from PPStructure) and raw text-block parsing.
    """

    def parse_html_table(self, html_string: str) -> Optional[pd.DataFrame]:
        """
        Parse an HTML table string (from PPStructure) into a DataFrame.
        
        Args:
            html_string: HTML table markup.
            
        Returns:
            DataFrame or None if parsing fails.
        """
        try:
            from bs4 import BeautifulSoup

            soup = BeautifulSoup(html_string, 'lxml')
            table = soup.find('table')
            if table is None:
                table = soup  # Maybe the whole string is the table

            rows = []
            for tr in table.find_all('tr'):
                cells = []
                for td in tr.find_all(['td', 'th']):
                    text = td.get_text(strip=True)
                    cells.append(text)
                if cells:
                    rows.append(cells)

            if not rows:
                return None

            # Detect if first row is a header
            if self._is_header_row(rows[0], rows[1:]):
                df = pd.DataFrame(rows[1:], columns=rows[0])
            else:
                df = pd.DataFrame(rows)
                df.columns = [f"Column_{i+1}" for i in range(len(df.columns))]

            logger.info(f"Parsed HTML table: {df.shape[0]} rows × {df.shape[1]} columns")
            return df

        except Exception as e:
            logger.error(f"HTML table parsing failed: {e}")
            return None

    def parse_text_blocks(self, text_blocks: list) -> Optional[pd.DataFrame]:
        """
        Parse raw OCR text blocks into a structured DataFrame.
        Groups text by Y-coordinate to form rows, then splits by X-gaps for columns.
        
        Args:
            text_blocks: List of dicts with 'text', 'confidence', 'bbox' keys.
            
        Returns:
            DataFrame or None if parsing fails.
        """
        if not text_blocks:
            return None

        try:
            # Sort by vertical position (top of bbox)
            sorted_blocks = sorted(text_blocks, key=lambda b: b['bbox'][0][1])

            # Group into rows by Y proximity
            rows_grouped = []
            current_row = [sorted_blocks[0]]
            threshold_y = 15  # pixels

            for block in sorted_blocks[1:]:
                current_y = block['bbox'][0][1]
                prev_y = current_row[-1]['bbox'][0][1]

                if abs(current_y - prev_y) < threshold_y:
                    current_row.append(block)
                else:
                    rows_grouped.append(current_row)
                    current_row = [block]

            rows_grouped.append(current_row)

            # Sort each row by X position (left to right)
            parsed_rows = []
            for row_blocks in rows_grouped:
                row_blocks.sort(key=lambda b: b['bbox'][0][0])
                row_texts = [b['text'] for b in row_blocks]
                parsed_rows.append(row_texts)

            if not parsed_rows:
                return None

            # Normalize column count
            max_cols = max(len(r) for r in parsed_rows)
            for row in parsed_rows:
                while len(row) < max_cols:
                    row.append("")

            # Detect header
            if len(parsed_rows) > 1 and self._is_header_row(parsed_rows[0], parsed_rows[1:]):
                df = pd.DataFrame(parsed_rows[1:], columns=parsed_rows[0])
            else:
                df = pd.DataFrame(parsed_rows)
                df.columns = [f"Column_{i+1}" for i in range(len(df.columns))]

            logger.info(f"Parsed text blocks: {df.shape[0]} rows × {df.shape[1]} columns")
            return df

        except Exception as e:
            logger.error(f"Text block parsing failed: {e}")
            return None

    def merge_tables(self, dataframes: List[pd.DataFrame]) -> pd.DataFrame:
        """
        Merge multiple DataFrames from different pages into a single DataFrame.
        Attempts to align columns across pages.
        
        Args:
            dataframes: List of DataFrames to merge.
            
        Returns:
            Merged DataFrame.
        """
        if not dataframes:
            return pd.DataFrame()

        if len(dataframes) == 1:
            return dataframes[0].copy()

        # Use the first DataFrame's columns as reference
        reference_cols = list(dataframes[0].columns)
        merged_dfs = [dataframes[0]]

        for df in dataframes[1:]:
            # Check if this page has the same header (duplicate header from screenshot)
            if len(df) > 0:
                first_row = df.iloc[0].tolist()
                # Check if first row matches reference columns (repeated header)
                if self._rows_match_headers(first_row, reference_cols):
                    df = df.iloc[1:]  # Skip the duplicate header

            # Try to align columns
            if list(df.columns) != reference_cols:
                if len(df.columns) == len(reference_cols):
                    df.columns = reference_cols
                else:
                    # Different column count - try best effort alignment
                    logger.warning(
                        f"Column mismatch: expected {len(reference_cols)}, "
                        f"got {len(df.columns)}. Attempting alignment."
                    )
                    df = self._align_columns(df, reference_cols)

            merged_dfs.append(df)

        result = pd.concat(merged_dfs, ignore_index=True)
        logger.info(f"Merged {len(dataframes)} tables: {result.shape[0]} rows × {result.shape[1]} columns")
        return result

    def detect_headers(self, df: pd.DataFrame) -> List[str]:
        """
        Heuristic to detect header-like row in the DataFrame.
        
        Returns:
            List of detected header names.
        """
        if df.empty:
            return []

        first_row = df.iloc[0].tolist()
        rest_rows = df.iloc[1:].values.tolist() if len(df) > 1 else []

        if self._is_header_row(first_row, rest_rows):
            return [str(val) for val in first_row]
        
        return list(df.columns)

    def _is_header_row(self, candidate: list, data_rows: list) -> bool:
        """
        Determine if a row is likely a header by checking:
        - Contains mostly non-numeric values
        - Different character pattern from data rows
        - No empty cells
        """
        if not candidate or not data_rows:
            return False

        # Check if candidate has mostly non-numeric values
        non_numeric_count = sum(
            1 for val in candidate 
            if val and not self._is_numeric(str(val))
        )
        
        if non_numeric_count < len(candidate) * 0.5:
            return False

        # Check if data rows have more numeric content than header
        if data_rows:
            first_data = data_rows[0]
            data_numeric = sum(
                1 for val in first_data 
                if val and self._is_numeric(str(val))
            )
            header_numeric = sum(
                1 for val in candidate 
                if val and self._is_numeric(str(val))
            )
            if data_numeric > header_numeric:
                return True

        # Check for empty header cells
        empty_count = sum(1 for val in candidate if not str(val).strip())
        if empty_count > len(candidate) * 0.3:
            return False

        return True

    def _is_numeric(self, text: str) -> bool:
        """Check if text is numeric (including decimals, commas, percentages)."""
        cleaned = text.strip().replace(',', '').replace('%', '').replace('$', '')
        try:
            float(cleaned)
            return True
        except ValueError:
            return False

    def _rows_match_headers(self, row: list, headers: list) -> bool:
        """Check if a row's values match the column headers (duplicate header detection)."""
        if len(row) != len(headers):
            return False
        
        matches = sum(
            1 for r, h in zip(row, headers)
            if str(r).strip().lower() == str(h).strip().lower()
        )
        return matches >= len(headers) * 0.7

    def _align_columns(self, df: pd.DataFrame, reference_cols: list) -> pd.DataFrame:
        """
        Attempt to align DataFrame columns to reference columns.
        Pads or truncates as needed.
        """
        current_cols = len(df.columns)
        target_cols = len(reference_cols)

        if current_cols < target_cols:
            # Pad with empty columns
            for i in range(current_cols, target_cols):
                df[reference_cols[i]] = ""
        elif current_cols > target_cols:
            # Keep only the first N columns
            df = df.iloc[:, :target_cols]

        df.columns = reference_cols
        return df
