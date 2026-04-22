"""
Screen2Excel - Session Manager
Save and restore project sessions, including image lists, extracted data,
column settings, and user preferences.
"""

import os
import json
import logging
from typing import Optional
from datetime import datetime

import pandas as pd
from PySide6.QtCore import QSettings

from utils.constants import APP_NAME, SESSION_EXTENSION

logger = logging.getLogger(__name__)


class SessionManager:
    """
    Manages saving/loading project sessions and user preferences.
    """

    def __init__(self):
        self.settings = QSettings(APP_NAME, APP_NAME)

    # ── Session Save/Load ─────────────────────────────────────────────────

    def save_session(self, filepath: str, image_paths: list,
                     dataframe: Optional[pd.DataFrame] = None,
                     column_names: Optional[dict] = None,
                     selected_columns: Optional[list] = None) -> bool:
        """
        Save a project session to a .s2e file.
        
        Args:
            filepath: Path to save the session file.
            image_paths: List of image file paths.
            dataframe: Extracted DataFrame (saved as JSON records).
            column_names: Column rename mapping {original: new_name}.
            selected_columns: List of selected column names for export.
            
        Returns:
            True if saved successfully.
        """
        try:
            session = {
                'version': '1.0',
                'timestamp': datetime.now().isoformat(),
                'image_paths': image_paths,
                'column_names': column_names or {},
                'selected_columns': selected_columns or [],
            }

            if dataframe is not None and not dataframe.empty:
                session['data'] = dataframe.to_json(orient='records')
                session['columns'] = list(dataframe.columns)
            else:
                session['data'] = None
                session['columns'] = []

            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(session, f, indent=2, ensure_ascii=False)

            logger.info(f"Session saved: {filepath}")
            self.set_last_session(filepath)
            return True

        except Exception as e:
            logger.error(f"Failed to save session: {e}")
            return False

    def load_session(self, filepath: str) -> Optional[dict]:
        """
        Load a project session from a .s2e file.
        
        Returns:
            Dict with keys: image_paths, dataframe, column_names, selected_columns.
            None on failure.
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                session = json.load(f)

            result = {
                'image_paths': session.get('image_paths', []),
                'column_names': session.get('column_names', {}),
                'selected_columns': session.get('selected_columns', []),
                'dataframe': None,
            }

            data_json = session.get('data')
            if data_json:
                result['dataframe'] = pd.read_json(data_json, orient='records')
                # Restore column order
                cols = session.get('columns', [])
                if cols and set(cols) == set(result['dataframe'].columns):
                    result['dataframe'] = result['dataframe'][cols]

            logger.info(f"Session loaded: {filepath}")
            self.set_last_session(filepath)
            return result

        except Exception as e:
            logger.error(f"Failed to load session: {e}")
            return None

    # ── User Preferences ──────────────────────────────────────────────────

    def get_theme(self) -> str:
        """Get saved theme preference ('dark' or 'light')."""
        return self.settings.value("theme", "dark")

    def set_theme(self, theme: str) -> None:
        """Save theme preference."""
        self.settings.setValue("theme", theme)

    def get_last_directory(self) -> str:
        """Get last used directory for file dialogs."""
        return self.settings.value("last_directory", os.path.expanduser("~"))

    def set_last_directory(self, directory: str) -> None:
        """Save last used directory."""
        self.settings.setValue("last_directory", directory)

    def get_last_session(self) -> str:
        """Get the path to the last saved session."""
        return self.settings.value("last_session", "")

    def set_last_session(self, filepath: str) -> None:
        """Save the path to the last session."""
        self.settings.setValue("last_session", filepath)

    def get_window_geometry(self) -> Optional[bytes]:
        """Get saved window geometry."""
        return self.settings.value("window_geometry")

    def set_window_geometry(self, geometry: bytes) -> None:
        """Save window geometry."""
        self.settings.setValue("window_geometry", geometry)

    def get_window_state(self) -> Optional[bytes]:
        """Get saved window state."""
        return self.settings.value("window_state")

    def set_window_state(self, state: bytes) -> None:
        """Save window state."""
        self.settings.setValue("window_state", state)

    def clear_cache(self) -> None:
        """Clear all cached settings."""
        self.settings.clear()
        logger.info("Settings cache cleared")
