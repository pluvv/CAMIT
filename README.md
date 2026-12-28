# CAMIT

**Contextual AI Multimodal Intelligence Technology**

CAMIT is an independent, local-first Windows desktop application for semantic discovery across a user's files and media. Its goal is to provide a cohesive search experience across documents, code, images, audio, and video while keeping indexing and retrieval under the user's control.

> CAMIT is an independent clean-room implementation. It does not include LumiFind source code, assets, or proprietary implementation details.

## Project status

**Milestone 0 — foundation.** The repository and architecture are being established. No feature should be considered complete until it has an implementation, automated tests, and a documented manual verification path.

## Design goals

- Local-first indexing and search; no cloud account required for core workflows.
- Windows desktop application with a responsive, keyboard-friendly interface.
- Incremental indexing with recoverable jobs and explicit pause/resume.
- Pluggable extractors and embedding backends.
- SQLite metadata and a replaceable vector-index layer.
- Resource-aware model scheduling for systems with limited RAM and VRAM.
- Clear privacy controls, exclusions, and index deletion.
- Observable progress, diagnostics, and reproducible tests.

## Planned capabilities

1. File discovery, metadata cataloguing, incremental indexing, and file watching.
2. Text extraction and semantic search for common documents and source code.
3. OCR for scanned documents and image text.
4. Image embeddings and natural-language image retrieval.
5. Audio transcription and semantic transcript search.
6. Video transcript search and sampled-frame visual indexing.
7. Multilingual embeddings and configurable model backends.
8. Similarity/related-file discovery, advanced filters, and result export.
9. Backup/restore, index health checks, and resource controls.

Capabilities are planned, not yet implemented. Feature parity will be measured against documented, independently verified behaviour—not assumed from a feature list.

## Development

- Target: Windows 10/11 x64.
- Runtime: Python 3.11+.
- UI: PySide6.
- Metadata: SQLite.
- Tests: pytest.

Create an environment and install the development dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
pytest
```

See [the architecture](docs/ARCHITECTURE.md), [the roadmap](docs/ROADMAP.md), and [the development guide](CONTRIBUTING.md).
