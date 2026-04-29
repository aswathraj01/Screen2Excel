"""
Screen2Excel — Main Entry Point
Initializes the PySide6 application, loads theme, and launches the main window.
"""

import sys
import os
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("Screen2Excel")


def get_resource_path(relative_path: str) -> str:
    """Get absolute path to resource, works for dev and PyInstaller."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), relative_path)


def load_stylesheet(theme: str = "dark") -> str:
    """Load and process the QSS stylesheet with theme colors."""
    qss_path = get_resource_path(os.path.join("assets", "style.qss"))

    if not os.path.exists(qss_path):
        logger.warning(f"Stylesheet not found: {qss_path}")
        return ""

    with open(qss_path, 'r', encoding='utf-8') as f:
        stylesheet = f.read()

    # Select theme colors
    if theme == "light":
        from utils.constants import LightTheme as T
    else:
        from utils.constants import DarkTheme as T

    # Replace all CSS variable placeholders
    replacements = {
        "VAR_BG_PRIMARY": T.BG_PRIMARY,
        "VAR_BG_SECONDARY": T.BG_SECONDARY,
        "VAR_BG_TERTIARY": T.BG_TERTIARY,
        "VAR_BG_CARD": T.BG_CARD,
        "VAR_BG_HOVER": T.BG_HOVER,
        "VAR_BG_INPUT": T.BG_INPUT,
        "VAR_TEXT_PRIMARY": T.TEXT_PRIMARY,
        "VAR_TEXT_SECONDARY": T.TEXT_SECONDARY,
        "VAR_TEXT_MUTED": T.TEXT_MUTED,
        "VAR_ACCENT_BLUE": T.ACCENT_BLUE,
        "VAR_ACCENT_PURPLE": T.ACCENT_PURPLE,
        "VAR_ACCENT_GREEN": T.ACCENT_GREEN,
        "VAR_ACCENT_RED": T.ACCENT_RED,
        "VAR_BORDER": T.BORDER,
        "VAR_BORDER_ACTIVE": T.BORDER_ACTIVE,
        "VAR_SIDEBAR_BG": T.SIDEBAR_BG,
        "VAR_SIDEBAR_ACTIVE": T.SIDEBAR_ACTIVE,
        "VAR_SIDEBAR_HOVER": T.SIDEBAR_HOVER,
    }

    for var, val in replacements.items():
        stylesheet = stylesheet.replace(var, val)

    return stylesheet


def main():
    """Application entry point."""
    # Enable high-DPI scaling
    os.environ["QT_ENABLE_HIGHDPI_SCALING"] = "1"

    from PySide6.QtWidgets import QApplication
    from PySide6.QtGui import QFont, QFontDatabase
    from PySide6.QtCore import Qt

    app = QApplication(sys.argv)

    # Set application metadata
    app.setApplicationName("Screen2Excel")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("Screen2Excel")

    # Load Inter font (fallback to system font)
    font_path = get_resource_path(os.path.join("assets", "fonts"))
    if os.path.exists(font_path):
        for font_file in os.listdir(font_path):
            if font_file.endswith(('.ttf', '.otf')):
                QFontDatabase.addApplicationFont(os.path.join(font_path, font_file))

    # Set default font
    font = QFont("Inter", 11)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    # Load saved theme preference
    from core.session import SessionManager
    session = SessionManager()
    theme = session.get_theme()

    # Apply stylesheet
    stylesheet = load_stylesheet(theme)
    if stylesheet:
        app.setStyleSheet(stylesheet)

    # Create and show main window
    from ui.main_window import MainWindow
    window = MainWindow()
    window.show()

    logger.info("Screen2Excel started successfully")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
