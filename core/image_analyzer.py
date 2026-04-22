"""
Screen2Excel - Image Analyzer
Image validation, blur detection (Laplacian variance), and thumbnail generation.
"""

import os
import logging
from typing import Tuple, Optional

logger = logging.getLogger(__name__)


class ImageAnalyzer:
    """
    Analyzes images for validity, blur quality, and generates thumbnails.
    """

    def is_valid_image(self, filepath: str) -> bool:
        """
        Check if a file is a valid, readable image.
        
        Args:
            filepath: Path to the image file.
            
        Returns:
            True if the file is a valid image.
        """
        if not os.path.exists(filepath):
            return False

        if not os.path.isfile(filepath):
            return False

        if os.path.getsize(filepath) == 0:
            return False

        try:
            import cv2
            img = cv2.imread(filepath)
            return img is not None and img.size > 0
        except Exception:
            return False

    def detect_blur(self, filepath: str) -> float:
        """
        Detect image blur using Laplacian variance.
        Lower score = more blurry. Threshold ~100 for usable OCR.
        
        Args:
            filepath: Path to the image file.
            
        Returns:
            Blur score (Laplacian variance). Higher = sharper.
        """
        try:
            import cv2
            img = cv2.imread(filepath, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return 0.0

            laplacian = cv2.Laplacian(img, cv2.CV_64F)
            score = laplacian.var()
            
            logger.debug(f"Blur score for {filepath}: {score:.2f}")
            return float(score)

        except Exception as e:
            logger.error(f"Blur detection failed for {filepath}: {e}")
            return 0.0

    def get_dimensions(self, filepath: str) -> Tuple[int, int]:
        """
        Get image dimensions (width, height).
        """
        try:
            import cv2
            img = cv2.imread(filepath)
            if img is not None:
                h, w = img.shape[:2]
                return (w, h)
        except Exception:
            pass
        return (0, 0)

    def get_thumbnail(self, filepath: str, size: int = 160) -> Optional[object]:
        """
        Generate a thumbnail QPixmap from an image file.
        
        Args:
            filepath: Path to the image file.
            size: Maximum dimension for the thumbnail.
            
        Returns:
            QPixmap thumbnail, or None on failure.
        """
        try:
            from PySide6.QtGui import QPixmap
            from PySide6.QtCore import Qt

            pixmap = QPixmap(filepath)
            if pixmap.isNull():
                return None

            return pixmap.scaled(
                size, size,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

        except Exception as e:
            logger.error(f"Thumbnail generation failed for {filepath}: {e}")
            return None

    def get_image_info(self, filepath: str) -> dict:
        """
        Get comprehensive info about an image.
        
        Returns:
            Dict with valid, file_size, dimensions, blur_score, is_blurry.
        """
        info = {
            'valid': False,
            'file_size': 0,
            'dimensions': (0, 0),
            'blur_score': 0.0,
            'is_blurry': False,
            'filename': os.path.basename(filepath),
        }

        if not os.path.exists(filepath):
            return info

        info['file_size'] = os.path.getsize(filepath)
        info['valid'] = self.is_valid_image(filepath)

        if info['valid']:
            info['dimensions'] = self.get_dimensions(filepath)
            info['blur_score'] = self.detect_blur(filepath)
            info['is_blurry'] = info['blur_score'] < 100.0

        return info
