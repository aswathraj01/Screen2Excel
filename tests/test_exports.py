import csv
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

from export.csv_exporter import CSVExporter
from export.excel_exporter import ExcelExporter


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.root = Path(self.tempdir.name)
        self.addCleanup(self.tempdir.cleanup)

    def test_excel_treats_ocr_headers_and_values_as_text(self):
        df = pd.DataFrame(
            [["=1+1", "#N/A", "00123", -42], ["@text", "普通", "-12", 2.5]],
            columns=["=2+2", "Error", "ID", "Number"],
        )
        target = self.root / "output.xlsx"
        ExcelExporter().export(df, str(target))
        wb = load_workbook(target)
        self.addCleanup(wb.close)
        ws = wb.active
        for row, col, expected in [
            (1, 1, "=2+2"), (2, 1, "=1+1"), (2, 2, "#N/A"),
            (2, 3, "00123"), (3, 1, "@text"), (3, 2, "普通"), (3, 3, "-12"),
        ]:
            self.assertEqual(ws.cell(row, col).data_type, "s")
            self.assertEqual(ws.cell(row, col).value, expected)
        self.assertEqual(ws["D2"].data_type, "n")
        self.assertEqual(ws["D2"].value, -42)
        self.assertEqual(ws["D3"].value, 2.5)
        self.assertEqual(ws.freeze_panes, "A2")
        self.assertEqual(ws.auto_filter.ref, "A1:D3")

    def test_csv_protects_headers_and_text_preserving_numeric_types(self):
        df = pd.DataFrame(
            [["=1+1", -42, 'a,"b"'], [" +text", 2, "தமிழ்"],
             ["@text", 3, "plain"], ["-12", 4, "line\nbreak"],
             ["\ttext", 5, "00123"], ["＝1+1", 6, ""],
             ["\rtext", 7, None], ["\ntext", 8, "normal"]],
            columns=["=2+2", "Number", "@Label"],
        )
        original = df.copy(deep=True)
        target = self.root / "output.csv"
        CSVExporter().export(df, str(target))
        self.assertTrue(target.read_bytes().startswith(b"\xef\xbb\xbf"))
        with target.open(encoding="utf-8-sig", newline="") as handle:
            rows = list(csv.reader(handle))
        self.assertEqual(rows[0], ["'=2+2", "Number", "'@Label"])
        self.assertEqual(rows[1], ["'=1+1", "-42", 'a,"b"'])
        self.assertEqual([row[0] for row in rows[2:]],
                         ["' +text", "'@text", "'-12", "'\ttext", "'＝1+1",
                          "'\rtext", "'\ntext"])
        self.assertEqual(rows[2][2], "தமிழ்")
        self.assertEqual(rows[4][2], "line\nbreak")
        self.assertEqual(rows[5][2], "00123")
        pd.testing.assert_frame_equal(df, original)

    def test_empty_exports_rejected(self):
        for exporter, suffix in [(ExcelExporter(), ".xlsx"), (CSVExporter(), ".csv")]:
            with self.subTest(suffix=suffix):
                target = self.root / ("empty" + suffix)
                with self.assertRaises(ValueError):
                    exporter.export(pd.DataFrame(), str(target))
                self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()
