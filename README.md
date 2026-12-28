# CAMIT

**Contextual AI Multimodal Intelligence Technology**

CAMIT is an independent, local-first Windows desktop application for semantic discovery across a user's files and media. Its goal is to provide a cohesive search experience across documents, code, images, audio, and video while keeping indexing and retrieval under the user's control.

> CAMIT is an independent clean-room implementation. It does not include LumiFind source code, assets, or proprietary implementation details.

## Project status

**Early alpha — local text search is usable, with additional media prototypes available through the CLI/API.** The Windows desktop shell can add folders, index supported local documents, filter search by file extension/path, open results, export matches, and back up/restore the SQLite index.

Implemented formats include plain text, Markdown, HTML/XML, JSON/notebooks, source code, exported EML messages and text attachments. PDF, DOCX, XLSX, XLSM, and PPTX extraction are available through the optional `text` extra. Image metadata indexing is available through `media`; optional local Tesseract OCR, local CLIP image/video retrieval, and local faster-whisper transcription are available through separate extras and CLI/API prototypes. A polling watcher is available through the CLI. Semantic and media workflows are not yet integrated into the desktop UI, and no real-model accuracy or performance claims are made.

See [the clean-room capability comparison](docs/FEATURE_PARITY.md) for a feature-by-feature status against LumiFind's public documentation.

## Design goals

- Local-first indexing and search; no cloud account required for core workflows.
- Windows desktop application with a responsive, keyboard-friendly interface.
- Incremental indexing with unchanged-file skipping; crash recovery and pause/resume remain planned.
- Pluggable extractors and embedding backends.
- SQLite metadata and a replaceable vector-index layer.
- Resource-aware model scheduling for systems with limited RAM and VRAM.
- Read-only source-file handling, local exclusions, and documented index privacy boundaries.
- Observable progress, diagnostics, and reproducible tests.

## Remaining work

1. Integrate semantic, image, audio, and video search into the desktop UI.
2. Add pause/resume, durable job checkpoints, crash recovery, and deletion reconciliation.
3. Add live mailbox synchronisation and broader email attachment extraction.
4. Add multilingual evaluation, model management, and hybrid retrieval/reranking.
5. Add thumbnail cache, visual result previews, and timestamp-aware video playback.
6. Add installer, index health/repair, accessibility, and resource benchmarks.
7. Close the remaining gaps in [the feature parity matrix](docs/FEATURE_PARITY.md).

The media/semantic APIs are prototypes, not a finished Pro-equivalent product.

## Development

- Target: Windows 10/11 x64.
- Runtime: Python 3.11+.
- UI: PySide6.
- Metadata: SQLite.
- Tests: pytest.

Create an environment and install the development and desktop dependencies:

```powershell
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,text,desktop]"
pytest
```

See the [CLI guide](docs/CLI.md), [the text indexing guide](docs/TEXT_SEARCH.md), [the architecture](docs/ARCHITECTURE.md), [the roadmap](docs/ROADMAP.md), [the security notes](SECURITY.md), and [the development guide](CONTRIBUTING.md).
