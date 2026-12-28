"""Local text extraction adapters.

The core extractor supports text and source formats using only the Python standard
library. PDF and DOCX support is optional and fails with an actionable message when
their extra dependencies are not installed.
"""

from __future__ import annotations

import html
import json
from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser
from pathlib import Path

TEXT_EXTENSIONS = {
    ".txt", ".md", ".markdown", ".rst", ".csv", ".tsv", ".log",
    ".py", ".pyi", ".js", ".jsx", ".ts", ".tsx", ".java", ".kt",
    ".c", ".h", ".cpp", ".hpp", ".cs", ".go", ".rs", ".rb", ".php",
    ".swift", ".scala", ".sh", ".ps1", ".bat", ".cmd", ".sql",
    ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".xml",
    ".html", ".htm", ".css", ".scss", ".less", ".json", ".ipynb",
    ".dockerfile", ".gitignore", ".env.example",
}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".gif"}

MAX_EXTRACTED_CHARACTERS = 2_000_000


class _HTMLTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self._hidden_depth += 1

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"} and self._hidden_depth:
            self._hidden_depth -= 1

    def handle_data(self, data: str) -> None:
        if not self._hidden_depth:
            cleaned = data.strip()
            if cleaned:
                self.parts.append(cleaned)


def _read_text(path: Path) -> str:
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    elif raw.startswith(b"\xef\xbb\xbf"):
        text = raw.decode("utf-8-sig")
    else:
        text = raw.decode("utf-8", errors="replace")
    return text[:MAX_EXTRACTED_CHARACTERS]


def extract_text(path: Path) -> str:
    """Extract searchable text from a supported file or raise a clear exception."""
    suffix = path.suffix.lower()
    name = path.name.lower()

    if suffix in TEXT_EXTENSIONS or name in {".gitignore", "dockerfile", "makefile"}:
        text = _read_text(path)
        if suffix in {".html", ".htm", ".xml"}:
            parser = _HTMLTextParser()
            parser.feed(text)
            return html.unescape("\n".join(parser.parts))[:MAX_EXTRACTED_CHARACTERS]
        if suffix == ".ipynb":
            try:
                notebook = json.loads(text)
                cells = notebook.get("cells", [])
                return "\n".join(
                    "".join(cell.get("source", []))
                    for cell in cells
                    if isinstance(cell, dict)
                )[:MAX_EXTRACTED_CHARACTERS]
            except (json.JSONDecodeError, AttributeError, TypeError):
                return text
        return text

    if suffix == ".eml":
        message = BytesParser(policy=policy.default).parsebytes(path.read_bytes())
        parts = [
            f"Subject: {message.get('subject', '')}",
            f"From: {message.get('from', '')}",
            f"To: {message.get('to', '')}",
            f"Date: {message.get('date', '')}",
        ]
        if message.is_multipart():
            body_parts = message.walk()
        else:
            body_parts = [message]
        for part in body_parts:
            if part.get_content_disposition() == "attachment":
                filename = part.get_filename()
                if filename:
                    parts.append(f"Attachment: {filename}")
                if part.get_content_maintype() == "text":
                    try:
                        parts.append(str(part.get_content()))
                    except (LookupError, UnicodeError):
                        pass
            elif part.get_content_type() == "text/plain":
                try:
                    parts.append(str(part.get_content()))
                except (LookupError, UnicodeError):
                    pass
        return "\n".join(parts)[:MAX_EXTRACTED_CHARACTERS]

    if suffix in IMAGE_EXTENSIONS:
        try:
            from PIL import ExifTags, Image
        except ImportError as exc:
            raise RuntimeError(
                'Image metadata support requires: pip install -e ".[media]"'
            ) from exc
        with Image.open(path) as image:
            width, height = image.size
            metadata = [
                f"Image file: {path.name}",
                f"Format: {image.format or 'unknown'}",
                f"Dimensions: {width} x {height}",
                f"Colour mode: {image.mode}",
            ]
            exif = image.getexif()
            safe_tags = {"DateTime", "Make", "Model", "Software", "ImageDescription"}
            for tag_id, value in exif.items():
                tag = ExifTags.TAGS.get(tag_id, str(tag_id))
                if tag in safe_tags and isinstance(value, (str, int, float)):
                    metadata.append(f"{tag}: {value}")
        try:
            from camit.ocr import extract_image_text
            ocr_text = extract_image_text(path)
        except RuntimeError:
            ocr_text = ""
        if ocr_text.strip():
            metadata.extend(["OCR text:", ocr_text])
        return "\n".join(metadata)

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError('PDF support requires: pip install -e ".[text]"') from exc
        reader = PdfReader(str(path))
        pages: list[str] = []
        for page in reader.pages:
            pages.append(page.extract_text() or "")
            if sum(map(len, pages)) >= MAX_EXTRACTED_CHARACTERS:
                break
        return "\n".join(pages)[:MAX_EXTRACTED_CHARACTERS]

    if suffix in {".xlsx", ".xlsm"}:
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise RuntimeError('Spreadsheet support requires: pip install -e ".[text]"') from exc
        workbook = load_workbook(path, read_only=True, data_only=True)
        parts: list[str] = []
        try:
            for sheet in workbook.worksheets:
                parts.append(sheet.title)
                for row in sheet.iter_rows(values_only=True):
                    values = [str(value) for value in row if value is not None]
                    if values:
                        parts.append(" | ".join(values))
                    if sum(map(len, parts)) >= MAX_EXTRACTED_CHARACTERS:
                        break
                if sum(map(len, parts)) >= MAX_EXTRACTED_CHARACTERS:
                    break
        finally:
            workbook.close()
        return "\n".join(parts)[:MAX_EXTRACTED_CHARACTERS]

    if suffix == ".pptx":
        try:
            from pptx import Presentation
        except ImportError as exc:
            raise RuntimeError('PowerPoint support requires: pip install -e ".[text]"') from exc
        presentation = Presentation(str(path))
        parts: list[str] = []
        for slide_number, slide in enumerate(presentation.slides, start=1):
            parts.append(f"Slide {slide_number}")
            for shape in slide.shapes:
                if getattr(shape, "has_text_frame", False):
                    parts.append(shape.text)
                if getattr(shape, "has_table", False):
                    for row in shape.table.rows:
                        parts.append(" | ".join(cell.text for cell in row.cells))
                if sum(map(len, parts)) >= MAX_EXTRACTED_CHARACTERS:
                    break
            if sum(map(len, parts)) >= MAX_EXTRACTED_CHARACTERS:
                break
        return "\n".join(parts)[:MAX_EXTRACTED_CHARACTERS]

    if suffix == ".docx":
        try:
            from docx import Document
        except ImportError as exc:
            raise RuntimeError('DOCX support requires: pip install -e ".[text]"') from exc
        document = Document(str(path))
        parts = [paragraph.text for paragraph in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(parts)[:MAX_EXTRACTED_CHARACTERS]

    raise ValueError(f"Unsupported text format: {suffix or '[no extension]'}")
