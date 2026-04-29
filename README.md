# Screen2Excel

> **AI-Powered Screenshot to Excel Converter**
> Convert multiple screenshots containing tabular data into clean, formatted Excel files.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![PySide6](https://img.shields.io/badge/GUI-PySide6-green?style=flat-square)
![PaddleOCR](https://img.shields.io/badge/OCR-PaddleOCR-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-purple?style=flat-square)

## ✨ Features

- **📤 Multi-Image Upload** — Drag & drop or browse for screenshots (PNG, JPG, BMP, TIFF, WebP)
- **🔍 AI-Powered OCR** — PaddleOCR PPStructure for accurate table extraction
- **📊 Data Preview** — Interactive editable table with search, sort, and duplicate detection
- **✂️ Column Selection** — Choose which columns to export, rename headers on the fly
- **💾 Excel & CSV Export** — Professionally styled .xlsx with auto-width, frozen headers, and filters
- **🎨 Dark/Light Themes** — Futuristic dark theme with neon accents, plus clean light mode
- **🧹 Smart Data Cleaning** — Auto-remove duplicates, empty rows, and fix OCR errors
- **⚠️ Blur Detection** — Warns you about blurry images that may reduce OCR accuracy
- **💾 Session Save/Load** — Save your work and resume later

## 📋 Requirements

- **Python 3.10+**
- **Windows 10/11** (tested), Linux/macOS (should work)
- **~500 MB disk space** (for PaddleOCR models, downloaded on first use)

## 🚀 Installation

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/Screen2Excel.git
cd Screen2Excel
```

### 2. Create virtual environment (recommended)

```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate # Linux/macOS
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
python main.py
```

> **Note:** On first run, PaddleOCR will download OCR models (~150 MB). This is a one-time download.

## 🏗️ Building Windows EXE

### Install PyInstaller

```bash
pip install pyinstaller
```

### Build the EXE

```bash
pyinstaller --name Screen2Excel ^
    --windowed ^
    --icon=assets/icons/app_icon.ico ^
    --add-data "assets;assets" ^
    --hidden-import=paddleocr ^
    --hidden-import=paddle ^
    --collect-all paddleocr ^
    --collect-all paddle ^
    main.py
```

The executable will be in `dist/Screen2Excel/`.

## 📁 Project Structure

```
Screen2Excel/
├── main.py                     # Entry point
├── requirements.txt            # Dependencies
├── assets/
│   ├── style.qss               # Dark/Light theme stylesheet
│   ├── icons/                  # SVG icons
│   └── fonts/                  # Inter font files
├── ui/                         # GUI layer
│   ├── main_window.py          # Main window + sidebar
│   ├── upload_page.py          # Image upload + thumbnails
│   ├── preview_page.py         # Editable data table
│   ├── export_page.py          # Column selection + export
│   ├── settings_page.py        # Theme, OCR info, cache
│   └── widgets/                # Reusable widgets
│       ├── sidebar.py          # Animated sidebar nav
│       ├── image_card.py       # Thumbnail card
│       ├── drop_zone.py        # Drag & drop area
│       ├── progress_overlay.py # Loading overlay
│       └── toast.py            # Notifications
├── core/                       # Business logic
│   ├── pipeline.py             # Extraction orchestrator
│   ├── data_cleaner.py         # Data cleaning utilities
│   ├── image_analyzer.py       # Blur detection, validation
│   └── session.py              # Save/load sessions
├── ocr/                        # OCR abstraction
│   ├── engine.py               # PaddleOCR wrapper
│   ├── table_parser.py         # HTML table → DataFrame
│   └── text_corrector.py       # OCR error correction
├── export/                     # Export functionality
│   ├── excel_exporter.py       # Styled .xlsx export
│   └── csv_exporter.py         # CSV export
└── utils/                      # Shared utilities
    ├── constants.py             # Colors, dimensions, config
    ├── helpers.py               # File/path utilities
    └── threads.py               # QThread workers
```

## 🎮 Usage

1. **Upload** — Drag & drop screenshots or click Browse
2. **Process** — Click "Start OCR Extraction" and wait for processing
3. **Preview** — Review and edit extracted data in the table
4. **Export** — Select columns, choose format, and save

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.