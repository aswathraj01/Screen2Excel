"""
Screen2Excel - Helper Utilities
Common utility functions used across the application.
"""

import os
import sys
import time
from pathlib import Path


def get_resource_path(relative_path: str) -> str:
    """Get absolute path to resource, works for dev and PyInstaller bundle."""
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f} GB"


def generate_unique_filename(directory: str, base_name: str, extension: str) -> str:
    """Generate a unique filename by appending a counter if file exists."""
    filepath = os.path.join(directory, f"{base_name}{extension}")
    if not os.path.exists(filepath):
        return filepath
    
    counter = 1
    while True:
        filepath = os.path.join(directory, f"{base_name}_{counter}{extension}")
        if not os.path.exists(filepath):
            return filepath
        counter += 1


def is_valid_image_extension(filepath: str) -> bool:
    """Check if the file has a supported image extension."""
    from utils.constants import SUPPORTED_EXTENSIONS
    ext = Path(filepath).suffix.lower()
    return ext in SUPPORTED_EXTENSIONS


def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text with ellipsis if exceeding max length."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def get_timestamp() -> str:
    """Get current timestamp string for filenames."""
    return time.strftime("%Y%m%d_%H%M%S")


def ensure_directory(path: str) -> None:
    """Ensure directory exists, create if it doesn't."""
    os.makedirs(path, exist_ok=True)


def get_app_data_dir() -> str:
    """Get application data directory for storing settings and cache."""
    if sys.platform == "win32":
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
    else:
        base = os.path.expanduser("~/.config")
    
    app_dir = os.path.join(base, "Screen2Excel")
    ensure_directory(app_dir)
    return app_dir


def get_cache_dir() -> str:
    """Get cache directory for temporary files."""
    cache_dir = os.path.join(get_app_data_dir(), "cache")
    ensure_directory(cache_dir)
    return cache_dir
