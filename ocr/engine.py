"""
Screen2Excel - OCR Engine
Wrapper around PaddleOCR's PPStructure for table extraction from screenshots.
Provides lazy initialization, error handling, and fallback text extraction.
"""

import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class OCREngine:
    """
    OCR Engine using PaddleOCR PPStructure for table-aware extraction.
    Falls back to standard OCR text extraction if table detection fails.
    """

    def __init__(self):
        self._table_engine = None
        self._ocr_engine = None
        self._initialized = False

    def _init_table_engine(self):
        """Lazy-initialize PPStructure engine (downloads models on first use)."""
        if self._table_engine is not None:
            return

        try:
            from paddleocr import PPStructure
            self._table_engine = PPStructure(
                show_log=False,
                recovery=True,
                lang='en',
                layout=True,
                table=True,
                ocr=True,
            )
            self._initialized = True
            logger.info("PPStructure engine initialized successfully.")
        except ImportError:
            logger.error("PaddleOCR is not installed. Run: pip install paddleocr paddlepaddle")
            raise RuntimeError(
                "PaddleOCR is not installed.\n"
                "Please run: pip install paddleocr paddlepaddle"
            )
        except Exception as e:
            logger.error(f"Failed to initialize PPStructure: {e}")
            raise RuntimeError(f"Failed to initialize OCR engine: {e}")

    def _init_ocr_engine(self):
        """Initialize standard PaddleOCR for fallback text extraction."""
        if self._ocr_engine is not None:
            return

        try:
            from paddleocr import PaddleOCR
            self._ocr_engine = PaddleOCR(
                use_angle_cls=True,
                lang='en',
                show_log=False,
            )
            logger.info("PaddleOCR fallback engine initialized.")
        except Exception as e:
            logger.warning(f"Failed to initialize fallback OCR: {e}")

    def extract_tables(self, image_path: str) -> list:
        """
        Extract table structures from an image using PPStructure.
        
        Args:
            image_path: Path to the image file.
            
        Returns:
            List of dictionaries with keys:
                - 'type': 'table' or 'text'
                - 'bbox': [x1, y1, x2, y2]
                - 'res': HTML string (for tables) or text blocks (for text)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        self._init_table_engine()

        try:
            import cv2
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Cannot read image: {image_path}")

            result = self._table_engine(img)

            tables = []
            for item in result:
                item_copy = dict(item)
                item_copy.pop('img', None)  # Remove raw image data
                tables.append(item_copy)

            logger.info(f"Extracted {len(tables)} regions from {image_path}")
            return tables

        except Exception as e:
            logger.error(f"Table extraction failed for {image_path}: {e}")
            raise

    def extract_text(self, image_path: str) -> list:
        """
        Fallback: Extract plain text from image using standard PaddleOCR.
        
        Args:
            image_path: Path to the image file.
            
        Returns:
            List of tuples: [(text, confidence), ...]
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        self._init_ocr_engine()

        if self._ocr_engine is None:
            raise RuntimeError("OCR engine is not available.")

        try:
            result = self._ocr_engine.ocr(image_path, cls=True)

            text_blocks = []
            if result and result[0]:
                for line in result[0]:
                    bbox = line[0]
                    text = line[1][0]
                    confidence = line[1][1]
                    text_blocks.append({
                        'text': text,
                        'confidence': confidence,
                        'bbox': bbox,
                    })

            logger.info(f"Extracted {len(text_blocks)} text blocks from {image_path}")
            return text_blocks

        except Exception as e:
            logger.error(f"Text extraction failed for {image_path}: {e}")
            raise

    @property
    def is_available(self) -> bool:
        """Check if PaddleOCR is installed and available."""
        try:
            import paddleocr
            return True
        except ImportError:
            return False

    def get_engine_info(self) -> dict:
        """Get information about the OCR engine."""
        info = {
            'engine': 'PaddleOCR PPStructure',
            'available': self.is_available,
            'initialized': self._initialized,
            'language': 'en',
        }

        try:
            import paddleocr
            info['version'] = getattr(paddleocr, '__version__', 'unknown')
        except ImportError:
            info['version'] = 'not installed'

        return info
