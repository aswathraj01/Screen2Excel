"""
Screen2Excel - OCR Engine
Wrapper around EasyOCR for text extraction from screenshots.
Provides lazy initialization, error handling, and structured output.
"""

import os
import logging
from typing import Optional, List

logger = logging.getLogger(__name__)


class OCREngine:
    """
    OCR Engine using EasyOCR for text extraction from screenshots.
    EasyOCR provides reliable cross-platform CPU/GPU support.
    """

    def __init__(self):
        self._reader = None
        self._initialized = False

    def _init_reader(self):
        """Lazy-initialize EasyOCR reader (downloads models on first use)."""
        if self._reader is not None:
            return

        try:
            import easyocr
            self._reader = easyocr.Reader(
                ['en'],
                gpu=self._has_gpu(),
                verbose=False,
            )
            self._initialized = True
            logger.info("EasyOCR reader initialized successfully.")
        except ImportError:
            logger.error("EasyOCR is not installed. Run: pip install easyocr")
            raise RuntimeError(
                "EasyOCR is not installed.\n"
                "Please run: pip install easyocr"
            )
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR: {e}")
            raise RuntimeError(f"Failed to initialize OCR engine: {e}")

    def _has_gpu(self) -> bool:
        """Check if CUDA GPU is available for acceleration."""
        try:
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False

    def extract_text(self, image_path: str) -> List[dict]:
        """
        Extract text blocks from an image using EasyOCR.
        
        Args:
            image_path: Path to the image file.
            
        Returns:
            List of dicts with keys: 'text', 'confidence', 'bbox'.
            bbox is [[x1,y1],[x2,y2],[x3,y3],[x4,y4]] (four corners).
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        self._init_reader()

        try:
            results = self._reader.readtext(image_path)

            text_blocks = []
            for (bbox, text, confidence) in results:
                text_blocks.append({
                    'text': text,
                    'confidence': confidence,
                    'bbox': bbox,
                })

            logger.info(f"Extracted {len(text_blocks)} text blocks from {os.path.basename(image_path)}")
            return text_blocks

        except Exception as e:
            logger.error(f"Text extraction failed for {image_path}: {e}")
            raise

    @property
    def is_available(self) -> bool:
        """Check if EasyOCR is installed and available."""
        try:
            import easyocr
            return True
        except ImportError:
            return False

    def get_engine_info(self) -> dict:
        """Get information about the OCR engine."""
        info = {
            'engine': 'EasyOCR',
            'available': self.is_available,
            'initialized': self._initialized,
            'language': 'en',
            'gpu': self._has_gpu(),
        }

        try:
            import easyocr
            info['version'] = getattr(easyocr, '__version__', 'unknown')
        except ImportError:
            info['version'] = 'not installed'

        return info
