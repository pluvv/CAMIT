# CAMIT

**Contextual AI Multimodal Intelligence Technology**

CAMIT is an independent, local-first Windows desktop application for semantic discovery across a user's files and media. Its goal is to provide a cohesive search experience across documents, code, images, audio, and video while keeping indexing and retrieval under the user's control.

> CAMIT is an independent clean-room implementation. It does not include LumiFind source code, assets, or proprietary implementation details.

## Project status

**Early alpha — local text indexing and full-text search are implemented.** The Windows desktop shell can add folders, index supported local text files, and search their contents. An optional local semantic-vector engine is available as a developer API, but it is not yet wired into desktop search. Image, OCR, audio, video, and email search remain planned.

Implemented text formats include common plain-text, Markdown, HTML/XML, JSON, notebook, and source-code files. PDF, DOCX, XLSX, and XLSM extraction are optional through the `text` extra. Unsupported formats are recorded as extraction errors rather than silently indexed.

## Design goals

- Local-first indexing and search; no cloud account required for core workflows.
- Windows desktop application with a responsive, keyboard-friendly interface.
- Incremental indexing with recoverable jobs and explicit pause/resume.
- Pluggable extractors and embedding backends.
- SQLite metadata and a replaceable vector-index layer.
- Resource-aware model scheduling for systems with limited RAM and VRAM.
- Clear privacy controls, exclusions, and index deletion.
- Observable progress, diagnostics, and reproducible tests.

## Remaining planned capabilities

1. File watching, pause/resume, durable job checkpoints, and crash recovery.
2. Desktop integration of local semantic search and hybrid lexical/vector ranking.
3. OCR for scanned documents and image text.
4. Image embeddings and natural-language image retrieval.
5. Audio transcription and semantic transcript search.
6. Video transcript search and sampled-frame visual indexing.
7. Multilingual evaluation and configurable model backends.
8. Email/attachment indexing, advanced filters, and perceptual related-file discovery.
9. Installer, index health/repair, and target-hardware resource benchmarks.

These are not implemented yet. Feature parity will be measured against documented, independently verified behaviour—not assumed from a feature list.

## Development

- Target: Windows 10/11 x64.
- Runtime: Python 3.11+.
- UI: PySide6.
- Metadata: SQLite.
- Tests: pytest.

Create an environment and install the development and desktop dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev,text,desktop]"
pytest
```

See the [CLI guide](docs/CLI.md), [the text indexing guide](docs/TEXT_SEARCH.md), [the architecture](docs/ARCHITECTURE.md), [the roadmap](docs/ROADMAP.md), and [the development guide](CONTRIBUTING.md).
