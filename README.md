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

## 🛡️ Spreadsheet export behavior

- Excel (.xlsx) stores OCR strings and renamed headers as literal text, including
  formula-like text and identifiers with leading zeros. Actual numeric values
  remain numeric.
- CSV uses UTF-8 with a BOM and CRLF line endings. To reduce the risk of
  spreadsheet formula interpretation, text fields and headers starting with
  formula-like characters (including after leading whitespace) or a leading
  tab/newline/carriage return are prefixed with an apostrophe. Other CSV readers
  may display that prefix. Prefer .xlsx when exact cell text matters; CSV
  import behavior varies between spreadsheet applications.
- OCR is not guaranteed to be accurate. Verify sensitive figures and headings
  against the original before sharing an export.

## 🧪 Test the exporters

Run these local, GUI-free regression tests from the repository root:

```sh
python -m pip install "pandas>=2.1.0" "openpyxl>=3.1.0"
python -m unittest discover -s tests -v
```

Tests write synthetic workbooks and CSV files to temporary directories and
read them back to validate cell types, headers, numeric values, quoting, encoding,
and empty-input handling. No OCR model, webcam, or network service is needed for
these tests. They do not test live OCR, Excel's CSV import behavior, or the
packaged Windows GUI.
