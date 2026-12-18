# Screen2Excel

Turn screenshots of tables into editable Excel or CSV files. Screen2Excel is a Python desktop app built with PySide6 and EasyOCR.

## ✨ Features

- Import multiple screenshots and extract their tabular data with OCR.
- Preview and edit the extracted cells, select columns, and remove duplicate rows.
- Save the result as a formatted Excel workbook or a CSV file.

## 🚀 Run from source

Use Python 3.10 or newer.

```text
git clone https://github.com/aswathraj01/Screen2Excel.git
cd Screen2Excel
python -m venv .venv
```

Activate the environment with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS/Linux. Then run:

```text
python -m pip install -r requirements.txt
python main.py
```

EasyOCR may download model files on first use. Start with a sharp screenshot, check the extracted data against the original, and then export.

## 📦 Build the Windows app

On Windows, install PyInstaller with `python -m pip install pyinstaller`, then run `python -m PyInstaller build.spec`. Look for the build in `dist/Screen2Excel/`.
