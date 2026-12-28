"""Optional offline OCR adapter for local image files.

The Tesseract executable must be installed separately. No OCR service or remote API
is used. The adapter fails closed with a clear message when the dependency is absent.
"""

from __future__ import annotations

from pathlib import Path


def extract_image_text(path: Path, *, language: str = "eng") -> str:
    """Read text from an image using a locally installed Tesseract engine."""
    try:
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise RuntimeError('Image OCR requires: pip install -e ".[ocr]"') from exc

    try:
        with Image.open(path) as image:
            return pytesseract.image_to_string(image, lang=language)[:500_000]
    except pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract OCR executable was not found. Install Tesseract and add it to PATH."
        ) from exc
