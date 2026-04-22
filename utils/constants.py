"""
Screen2Excel - Application Constants
Centralized configuration for colors, fonts, sizes, and app metadata.
"""

# ── App Metadata ──────────────────────────────────────────────────────────────
APP_NAME = "Screen2Excel"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Screen2Excel Team"
APP_DESCRIPTION = "Convert screenshots to Excel with AI-powered OCR"

# ── Color Palette (Dark Theme) ────────────────────────────────────────────────
class DarkTheme:
    BG_PRIMARY = "#0d1117"
    BG_SECONDARY = "#161b22"
    BG_TERTIARY = "#21262d"
    BG_CARD = "#1c2128"
    BG_HOVER = "#292e36"
    BG_INPUT = "#0d1117"
    
    TEXT_PRIMARY = "#e6edf3"
    TEXT_SECONDARY = "#8b949e"
    TEXT_MUTED = "#484f58"
    
    ACCENT_BLUE = "#58a6ff"
    ACCENT_PURPLE = "#bc8cff"
    ACCENT_GREEN = "#3fb950"
    ACCENT_RED = "#f85149"
    ACCENT_ORANGE = "#d29922"
    ACCENT_CYAN = "#39d2c0"
    
    BORDER = "#30363d"
    BORDER_ACTIVE = "#58a6ff"
    
    GRADIENT_START = "#58a6ff"
    GRADIENT_END = "#bc8cff"
    
    SIDEBAR_BG = "#010409"
    SIDEBAR_ACTIVE = "#161b22"
    SIDEBAR_HOVER = "#0d1117"
    
    HEADER_BG = "#1a2332"
    
    SUCCESS = "#3fb950"
    WARNING = "#d29922"
    ERROR = "#f85149"
    INFO = "#58a6ff"

# ── Color Palette (Light Theme) ───────────────────────────────────────────────
class LightTheme:
    BG_PRIMARY = "#ffffff"
    BG_SECONDARY = "#f6f8fa"
    BG_TERTIARY = "#eaeef2"
    BG_CARD = "#ffffff"
    BG_HOVER = "#f3f4f6"
    BG_INPUT = "#f6f8fa"
    
    TEXT_PRIMARY = "#1f2328"
    TEXT_SECONDARY = "#656d76"
    TEXT_MUTED = "#8b949e"
    
    ACCENT_BLUE = "#0969da"
    ACCENT_PURPLE = "#8250df"
    ACCENT_GREEN = "#1a7f37"
    ACCENT_RED = "#cf222e"
    ACCENT_ORANGE = "#bf8700"
    ACCENT_CYAN = "#0891b2"
    
    BORDER = "#d0d7de"
    BORDER_ACTIVE = "#0969da"
    
    GRADIENT_START = "#0969da"
    GRADIENT_END = "#8250df"
    
    SIDEBAR_BG = "#f6f8fa"
    SIDEBAR_ACTIVE = "#ffffff"
    SIDEBAR_HOVER = "#eaeef2"
    
    HEADER_BG = "#e8ecf0"
    
    SUCCESS = "#1a7f37"
    WARNING = "#bf8700"
    ERROR = "#cf222e"
    INFO = "#0969da"

# ── Font Settings ─────────────────────────────────────────────────────────────
FONT_FAMILY = "Inter"
FONT_FAMILY_FALLBACK = "Segoe UI, Arial, sans-serif"
FONT_SIZE_SMALL = 11
FONT_SIZE_NORMAL = 13
FONT_SIZE_LARGE = 16
FONT_SIZE_HEADING = 22
FONT_SIZE_TITLE = 28

# ── UI Dimensions ─────────────────────────────────────────────────────────────
WINDOW_MIN_WIDTH = 1100
WINDOW_MIN_HEIGHT = 750
WINDOW_DEFAULT_WIDTH = 1400
WINDOW_DEFAULT_HEIGHT = 900

SIDEBAR_WIDTH_EXPANDED = 220
SIDEBAR_WIDTH_COLLAPSED = 64

CARD_WIDTH = 180
CARD_HEIGHT = 200
CARD_BORDER_RADIUS = 12

BUTTON_HEIGHT = 40
BUTTON_BORDER_RADIUS = 8

# ── Animation Durations (ms) ─────────────────────────────────────────────────
ANIM_FAST = 150
ANIM_NORMAL = 250
ANIM_SLOW = 400
ANIM_SIDEBAR = 300

# ── Supported Image Extensions ────────────────────────────────────────────────
SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif", ".webp"}
IMAGE_FILTER = "Images (*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.webp)"

# ── OCR Settings ──────────────────────────────────────────────────────────────
OCR_LANGUAGE = "en"
BLUR_THRESHOLD = 100.0  # Laplacian variance below this = blurry
MAX_IMAGE_DIMENSION = 4096  # Max width/height before resizing

# ── Export Settings ───────────────────────────────────────────────────────────
EXCEL_HEADER_COLOR = "1a2332"
EXCEL_HEADER_FONT_COLOR = "e6edf3"
EXCEL_ACCENT_COLOR = "58a6ff"

# ── Session Settings ──────────────────────────────────────────────────────────
SESSION_EXTENSION = ".s2e"
SESSION_FILTER = "Screen2Excel Session (*.s2e)"

# ── Navigation Pages ──────────────────────────────────────────────────────────
PAGE_UPLOAD = 0
PAGE_PREVIEW = 1
PAGE_EXPORT = 2
PAGE_SETTINGS = 3
