# Text indexing and search

## Current behaviour

CAMIT's desktop app supports this first end-to-end workflow:

1. Add one or more folders in the application.
2. Start indexing. The worker runs off the UI thread.
3. CAMIT discovers regular files without following file or directory symlinks.
4. It skips common generated/dependency directories (for example `.git`, `.venv`, `node_modules`, and `__pycache__`).
5. Supported text is extracted locally and stored in CAMIT's SQLite database.
6. Search uses SQLite FTS5 and returns matching file paths with text snippets.
7. Double-click a result to open the original file with the operating system's default application.
8. Export the current results to CSV or JSON.
9. Use the Index menu to create a consistent SQLite backup or restore a validated backup.

Indexing is incremental: unchanged files already marked indexed are skipped. A changed file is returned to pending state and re-extracted.

## Built-in formats

Plain text, Markdown, reStructuredText, CSV/TSV, logs, common programming languages, shell scripts, SQL, YAML, TOML, INI/config files, HTML, XML, CSS, JSON, Jupyter notebooks, and (with the `text` extra) PDF, DOCX, XLSX, XLSM, and PPTX, plus exported RFC822 `.eml` messages and text attachments. With the `media` extra, CAMIT also indexes image metadata (format, dimensions, colour mode, and selected non-location EXIF fields) for JPEG, PNG, WebP, BMP, TIFF, and GIF files.

Install the optional `text` extra for PDF and DOCX extraction:

```powershell
pip install -e ".[text,media]"
```

PDF extraction uses embedded text. Scanned/image-only PDFs are not yet OCR-processed. Image OCR is available for supported image files with the `ocr` extra and a separately installed Tesseract executable. Password-protected or malformed files may fail extraction and are reported in the catalogue.

## Storage and privacy

- Source files are read, not modified.
- Extracted text and file metadata are stored in the local CAMIT database under the OS application-data directory.
- The index is not encrypted in this alpha. Protect the Windows account and disk accordingly.
- Do not index sensitive folders unless you intend to store their extracted contents locally.
- No content is sent to a remote service by this indexing/search implementation.
- The current UI persists folder roots. Fine-grained exclusions are available through the indexing API; a dedicated exclusions UI is still planned.

## Optional offline image OCR

Install the Python wrapper and Pillow:

```powershell
pip install -e ".[ocr]"
```

Install the Tesseract OCR engine separately for Windows and ensure `tesseract.exe` is on PATH. CAMIT will attempt local OCR for image files during indexing; if the Python OCR dependencies or executable are unavailable, image metadata remains searchable but OCR text is omitted. No remote OCR service is used.

## Optional local semantic engine

The semantic engine can be used programmatically after installing the optional dependencies and placing a compatible SentenceTransformers model in a local directory:

```powershell
pip install -e ".[semantic]"
```

```python
from pathlib import Path

from camit.embeddings import LocalSentenceTransformer, SemanticSearch

database = Path("camit.sqlite3")
provider = LocalSentenceTransformer(Path("models/your-local-model"), device="cpu")
semantic = SemanticSearch(database, provider)
semantic.index("C:/Documents/notes.md", "Text extracted from the document")
for result in semantic.search("conceptually related query"):
    print(result.path, result.score, result.chunk)
```

The adapter uses local model files only and does not download model weights. CPU is the default device; CUDA is opt-in. CAMIT's desktop UI still uses lexical search only, and this semantic path needs real-model accuracy, latency, and memory benchmarks on target hardware.

## Current limitations

- The desktop UI currently uses lexical search. An optional local semantic embedding engine is now available to developers through the API; it requires a locally installed SentenceTransformers model and is not yet exposed in the desktop UI.
- Pause/resume and crash-safe job checkpoints are not yet implemented.
- Removed or renamed source files can leave stale entries until index maintenance is added.
- Backup/restore operates on the SQLite catalogue and search database; settings are stored separately in the CAMIT application-data directory.
- PDF/DOCX/spreadsheet/PowerPoint extraction and image metadata are optional. Local image OCR, audio transcription, and video-frame indexing are available through optional APIs/CLI commands but are not integrated into the desktop UI. EML exports are supported; live mailbox synchronisation is not implemented. The semantic backend is a prototype and needs target-hardware benchmarking.
- Search result ranking is SQLite BM25, not a learned reranker.
