"""
Screen2Excel - Worker Threads
QThread-based workers for OCR processing and file export to keep the UI responsive.
"""

import traceback
from PySide6.QtCore import QThread, Signal
import pandas as pd


class OCRWorker(QThread):
    """
    Background worker thread for OCR processing.
    Processes images sequentially through the extraction pipeline.
    """
    progress = Signal(int, str)        # (percentage, status_message)
    image_done = Signal(int, str)      # (image_index, status)
    finished = Signal(pd.DataFrame)    # Final merged DataFrame
    error = Signal(str)                # Error message

    def __init__(self, image_paths: list, parent=None):
        super().__init__(parent)
        self.image_paths = image_paths
        self._is_cancelled = False

    def cancel(self):
        """Request cancellation of the OCR process."""
        self._is_cancelled = True

    def run(self):
        """Execute OCR pipeline in background thread."""
        try:
            from core.pipeline import ExtractionPipeline
            
            pipeline = ExtractionPipeline()
            total = len(self.image_paths)
            all_dataframes = []

            self.progress.emit(0, "Initializing OCR engine...")

            for i, img_path in enumerate(self.image_paths):
                if self._is_cancelled:
                    self.progress.emit(0, "Cancelled")
                    return

                filename = img_path.split("\\")[-1].split("/")[-1]
                self.progress.emit(
                    int((i / total) * 100),
                    f"Processing {filename} ({i + 1}/{total})..."
                )

                try:
                    df = pipeline.process_single_image(img_path)
                    if df is not None and not df.empty:
                        all_dataframes.append(df)
                        self.image_done.emit(i, "success")
                    else:
                        self.image_done.emit(i, "no_data")
                except Exception as e:
                    self.image_done.emit(i, f"error: {str(e)}")

            self.progress.emit(90, "Merging extracted data...")

            if all_dataframes:
                merged_df = pipeline.merge_dataframes(all_dataframes)
                
                self.progress.emit(95, "Cleaning data...")
                cleaned_df = pipeline.clean_data(merged_df)
                
                self.progress.emit(100, "Complete!")
                self.finished.emit(cleaned_df)
            else:
                self.finished.emit(pd.DataFrame())

        except Exception as e:
            self.error.emit(f"OCR Error: {str(e)}\n{traceback.format_exc()}")


class ExportWorker(QThread):
    """
    Background worker thread for file export operations.
    """
    progress = Signal(int, str)    # (percentage, status_message)
    finished = Signal(str)         # Success message with filepath
    error = Signal(str)            # Error message

    def __init__(self, dataframe: pd.DataFrame, filepath: str,
                 selected_columns: list, export_format: str = "xlsx", parent=None):
        super().__init__(parent)
        self.dataframe = dataframe
        self.filepath = filepath
        self.selected_columns = selected_columns
        self.export_format = export_format

    def run(self):
        """Execute export in background thread."""
        try:
            self.progress.emit(10, "Preparing data...")

            # Filter to selected columns
            df_export = self.dataframe[self.selected_columns].copy()

            self.progress.emit(40, f"Writing {self.export_format.upper()} file...")

            if self.export_format == "xlsx":
                from export.excel_exporter import ExcelExporter
                exporter = ExcelExporter()
                exporter.export(df_export, self.filepath)
            elif self.export_format == "csv":
                from export.csv_exporter import CSVExporter
                exporter = CSVExporter()
                exporter.export(df_export, self.filepath)

            self.progress.emit(100, "Export complete!")
            self.finished.emit(self.filepath)

        except Exception as e:
            self.error.emit(f"Export Error: {str(e)}\n{traceback.format_exc()}")
