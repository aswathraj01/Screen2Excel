"""
Screen2Excel - Extraction Pipeline
Main orchestrator that coordinates image validation, OCR extraction,
table parsing, data merging, and cleaning into a single workflow.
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
        Process a single image through the full extraction pipeline.
        
        Args:
            image_path: Path to the screenshot image.
            
        Returns:
            DataFrame with extracted data, or None if extraction fails.
        """
        # Validate image
        if not self.image_analyzer.is_valid_image(image_path):
            logger.warning(f"Invalid image: {image_path}")
            return None

        # Try table extraction first (PPStructure)
        try:
            results = self.ocr_engine.extract_tables(image_path)
            
            if results:
                dataframes = []
                for item in results:
                    if item.get('type') == 'table':
                        html = item.get('res', {}).get('html', '')
                        if html:
                            df = self.table_parser.parse_html_table(html)
                            if df is not None and not df.empty:
                                dataframes.append(df)
                
                if dataframes:
                    # If multiple tables found in one image, stack them
                    if len(dataframes) == 1:
                        df = dataframes[0]
                    else:
                        df = pd.concat(dataframes, ignore_index=True)
                    
                    # Apply text corrections to all cells
                    df = self._apply_text_corrections(df)
                    logger.info(f"Table extraction successful: {df.shape}")
                    return df

            # Fallback: collect text regions and try to form a table
            text_blocks = []
            for item in results:
                if item.get('type') == 'text':
                    res = item.get('res', [])
                    if isinstance(res, list):
                        for text_item in res:
                            if isinstance(text_item, dict):
                                text_blocks.append(text_item)

            if not text_blocks:
                # Final fallback: raw OCR
                text_blocks = self.ocr_engine.extract_text(image_path)

            if text_blocks:
                df = self.table_parser.parse_text_blocks(text_blocks)
                if df is not None and not df.empty:
                    df = self._apply_text_corrections(df)
                    return df

        except Exception as e:
            logger.error(f"Pipeline error for {image_path}: {e}")

            # Last resort: try raw text OCR
            try:
                text_blocks = self.ocr_engine.extract_text(image_path)
                if text_blocks:
                    df = self.table_parser.parse_text_blocks(text_blocks)
                    if df is not None:
                        df = self._apply_text_corrections(df)
                        return df
            except Exception as e2:
                logger.error(f"Fallback OCR also failed: {e2}")

        return None

    def merge_dataframes(self, dataframes: List[pd.DataFrame]) -> pd.DataFrame:
        """
        Merge multiple DataFrames from different screenshots.
        
        Args:
            dataframes: List of DataFrames extracted from each image.
            
        Returns:
            Single merged DataFrame.
        """
        if not dataframes:
            return pd.DataFrame()

        return self.table_parser.merge_tables(dataframes)

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply all data cleaning steps to the merged DataFrame.
        
        Args:
            df: Raw merged DataFrame.
            
        Returns:
            Cleaned DataFrame.
        """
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
        """Apply text corrections to all string cells in the DataFrame."""
        for col in df.columns:
            df[col] = df[col].apply(
                lambda x: self.text_corrector.correct_cell(str(x)) if pd.notna(x) else x
            )
        return df

    def get_image_info(self, image_path: str) -> dict:
        """
        Get analysis info about an image.
        
        Returns:
            Dict with 'valid', 'blur_score', 'is_blurry', 'dimensions'.
        """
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
