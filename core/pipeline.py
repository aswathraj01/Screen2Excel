"""
Screen2Excel - Extraction Pipeline
Orchestrates image validation, OCR extraction, table parsing,
data merging, and cleaning into a single workflow.
"""

import logging
from typing import List, Optional
import pandas as pd

from ocr.engine import OCREngine
from ocr.table_parser import TableParser
from ocr.text_corrector import TextCorrector
from core.data_cleaner import DataCleaner
from core.image_analyzer import ImageAnalyzer

logger = logging.getLogger(__name__)


class ExtractionPipeline:
    """
    Orchestrates the full extraction workflow:
    Images → Validation → OCR → Parse → Merge → Clean → DataFrame
    """

    def __init__(self):
        self.ocr_engine = OCREngine()
        self.table_parser = TableParser()
        self.text_corrector = TextCorrector()
        self.data_cleaner = DataCleaner()
        self.image_analyzer = ImageAnalyzer()

    def process_single_image(self, image_path: str) -> Optional[pd.DataFrame]:
        """
        Process a single image through the extraction pipeline.
        
        Args:
            image_path: Path to the screenshot image.
            
        Returns:
            DataFrame with extracted data, or None if extraction fails.
        """
        # Validate image
        if not self.image_analyzer.is_valid_image(image_path):
            logger.warning(f"Invalid image: {image_path}")
            return None

        try:
            # Extract text blocks using EasyOCR
            text_blocks = self.ocr_engine.extract_text(image_path)

            if not text_blocks:
                logger.warning(f"No text found in: {image_path}")
                return None

            # Parse text blocks into a structured DataFrame
            df = self.table_parser.parse_text_blocks(text_blocks)

            if df is not None and not df.empty:
                # Apply text corrections
                df = self._apply_text_corrections(df)
                logger.info(f"Extraction successful: {df.shape}")
                return df
            else:
                logger.warning(f"Could not form table from: {image_path}")
                return None

        except Exception as e:
            logger.error(f"Pipeline error for {image_path}: {e}")
            return None

    def merge_dataframes(self, dataframes: List[pd.DataFrame]) -> pd.DataFrame:
        """Merge multiple DataFrames from different screenshots."""
        if not dataframes:
            return pd.DataFrame()
        return self.table_parser.merge_tables(dataframes)

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply all data cleaning steps to the merged DataFrame."""
        if df.empty:
            return df

        df = self.data_cleaner.strip_whitespace(df)
        df = self.data_cleaner.remove_empty_rows(df)
        df = self.data_cleaner.fix_common_ocr_errors(df)

        # Clean column headers
        new_columns = []
        for col in df.columns:
            cleaned = self.text_corrector.correct_header(str(col))
            new_columns.append(cleaned if cleaned else str(col))
        df.columns = new_columns

        logger.info(f"Data cleaned: {df.shape[0]} rows × {df.shape[1]} columns")
        return df

    def _apply_text_corrections(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply text corrections to all string cells."""
        for col in df.columns:
            df[col] = df[col].apply(
                lambda x: self.text_corrector.correct_cell(str(x)) if pd.notna(x) else x
            )
        return df

    def get_image_info(self, image_path: str) -> dict:
        """Get analysis info about an image."""
        info = {
            'valid': self.image_analyzer.is_valid_image(image_path),
            'blur_score': 0.0,
            'is_blurry': False,
            'dimensions': (0, 0),
        }
        if info['valid']:
            info['blur_score'] = self.image_analyzer.detect_blur(image_path)
            info['is_blurry'] = info['blur_score'] < 100.0
            info['dimensions'] = self.image_analyzer.get_dimensions(image_path)
        return info
