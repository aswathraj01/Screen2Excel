"""
Screen2Excel - Text Corrector
Post-OCR text cleaning: fixes common character misreads, trims artifacts,
and normalizes whitespace.
"""

import re
import logging

logger = logging.getLogger(__name__)


class TextCorrector:
    """
    Corrects common OCR misreads and cleans extracted text.
    """

    # Common OCR character substitution errors
    CHAR_SUBSTITUTIONS = {
        '|': 'I',
        '||': 'II',
        'l1': 'll',
        '0O': '00',
        'O0': 'OO',
        'rn': 'm',
        'vv': 'w',
        'cI': 'd',
        'Iil': 'III',
    }

    # Patterns to remove (OCR artifacts)
    ARTIFACT_PATTERNS = [
        r'^[|\\/_\-~`]+$',       # Lines that are only punctuation artifacts
        r'^\s*[\.\,\;\:]+\s*$',  # Lines that are only dots/commas
        r'^[^\w\s]{3,}$',        # Lines with 3+ consecutive special chars
    ]

    # Common OCR word-level mistakes
    WORD_CORRECTIONS = {
        'Narne': 'Name',
        'Nane': 'Name',
        'Nurnber': 'Number',
        'Ernail': 'Email',
        'Ernai1': 'Email',
        'Tota1': 'Total',
        'Arnount': 'Amount',
        'Arnount': 'Amount',
        'Acount': 'Account',
        'Adress': 'Address',
        'Addres': 'Address',
        'Cornpany': 'Company',
        'Cornplete': 'Complete',
        'Departrnent': 'Department',
        'Ernployee': 'Employee',
        'Salar y': 'Salary',
        'Sa1ary': 'Salary',
        'Ser1al': 'Serial',
        'Seria1': 'Serial',
        'S1.No': 'Sl.No',
        'S1 No': 'Sl No',
        'Sl.N0': 'Sl.No',
        'Desi gnation': 'Designation',
        'Quant1ty': 'Quantity',
        'Pr1ce': 'Price',
        'Descr1ption': 'Description',
        'Stat us': 'Status',
        'Pend1ng': 'Pending',
        'Cornpleted': 'Completed',
    }

    def correct_text(self, text: str) -> str:
        """
        Apply all text corrections to a string.
        
        Args:
            text: Raw OCR text.
            
        Returns:
            Corrected text.
        """
        if not text or not isinstance(text, str):
            return text

        text = text.strip()

        # Check if it's an artifact
        for pattern in self.ARTIFACT_PATTERNS:
            if re.match(pattern, text):
                return ""

        # Apply word corrections
        for wrong, correct in self.WORD_CORRECTIONS.items():
            text = text.replace(wrong, correct)

        # Fix common number/letter confusion in numeric context
        text = self._fix_numeric_context(text)

        # Normalize whitespace
        text = re.sub(r'\s+', ' ', text).strip()

        return text

    def correct_cell(self, value: str) -> str:
        """
        Correct a single cell value.
        Lighter processing than full text correction.
        """
        if not value or not isinstance(value, str):
            return value

        value = value.strip()

        # Remove leading/trailing special characters that are likely artifacts
        value = re.sub(r'^[|\\/_\-~]+', '', value)
        value = re.sub(r'[|\\/_\-~]+$', '', value)

        # Fix common substitutions
        for wrong, correct in self.WORD_CORRECTIONS.items():
            if wrong in value:
                value = value.replace(wrong, correct)

        # Fix number/letter confusion
        value = self._fix_numeric_context(value)

        return value.strip()

    def correct_header(self, header: str) -> str:
        """
        Correct a column header name.
        More aggressive cleaning for headers.
        """
        if not header or not isinstance(header, str):
            return header

        header = self.correct_cell(header)

        # Remove common prefixes/suffixes from OCR errors
        header = re.sub(r'^[\.\,\;\:\|\#]+', '', header)
        header = re.sub(r'[\.\,\;\:\|\#]+$', '', header)

        # Capitalize properly
        if header and header == header.upper() and len(header) > 3:
            # ALL CAPS → Title Case (but keep short abbreviations)
            header = header.title()

        return header.strip()

    def _fix_numeric_context(self, text: str) -> str:
        """Fix letter/number confusion in numeric-looking strings."""
        # If the text looks like it should be a number
        stripped = text.replace(',', '').replace(' ', '').replace('.', '', text.count('.') - 1 if '.' in text else 0)

        # Replace O with 0 and l/I with 1 in numeric context
        if self._looks_numeric(stripped):
            text = text.replace('O', '0').replace('o', '0')
            text = text.replace('l', '1').replace('I', '1')
            # But preserve 'I' if it's clearly a roman numeral or single letter
            if text in ('1', '11', '111'):
                pass  # Keep as is

        return text

    def _looks_numeric(self, text: str) -> bool:
        """Check if a string looks like it should be a number."""
        if not text:
            return False
        
        # Count digits vs letters
        digits = sum(1 for c in text if c.isdigit())
        letters = sum(1 for c in text if c.isalpha())
        
        if digits == 0:
            return False
        
        # If mostly digits, it's probably numeric
        return digits > letters and letters <= 2

    def batch_correct(self, texts: list) -> list:
        """Correct a batch of text strings."""
        return [self.correct_text(t) for t in texts]
