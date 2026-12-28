# LumiFind capability comparison and CAMIT scope

This is a clean-room requirements matrix based on LumiFind's public feature documentation and edition comparison. It is a compatibility target, not a claim that CAMIT is affiliated with or endorsed by LumiFind. CAMIT must use its own code, UI, models, names, and assets.

Status meanings:
- **Implemented**: a working code path exists in CAMIT.
- **Prototype**: a code path exists but is not integrated, comprehensively tested, or production-ready.
- **Partial**: only part of the documented behavior is present.
- **Not implemented**: no complete CAMIT implementation exists yet.

## Pro-oriented capabilities

| Capability | CAMIT status | Current evidence / gap |
|---|---|---|
| Local-first, offline document search | Implemented | SQLite FTS5; no network required for core search. |
| Semantic document search | Prototype | Local embedding adapter and vector store; desktop indexing/search does not yet configure or expose it. |
| Multilingual search (100+ languages) | Not verified | A local multilingual model can be supplied, but no 100-language compatibility or quality evaluation exists. |
| Typo-tolerant semantic retrieval | Prototype | Vector similarity exists; no calibrated typo benchmark or hybrid reranker. |
| File-name/path metadata search | Partial | Extension and path-fragment filters exist; dedicated metadata-only search and ranking are incomplete. |
| Image indexing and semantic image search | Prototype | Image metadata, optional OCR, and local CLIP adapter exist; not integrated in desktop UI. |
| Audio transcription and timestamp search | Prototype | Local faster-whisper adapter and CLI transcript indexing exist; no integrated audio search UI or full format validation. |
| Video frame search | Prototype | Local CLIP frame sampling/search exists; no object detector, audio-from-video pipeline, or timestamp-aware playback UI. |
| Custom local AI models | Partial | Local model-directory adapters exist for embeddings, CLIP, and Whisper; no unified model manager or guided setup. |
| Email search | Partial | Exported EML parsing exists; MSG, live mailbox sync, and comprehensive attachment formats are missing. |
| File watcher | Partial | Polling CLI watcher exists; desktop integration, efficient event batching, and deletion reconciliation are missing. |
| Incremental indexing | Implemented | Unchanged-file skipping is implemented. |
| Pause/resume and durable checkpoints | Not implemented | Index jobs cannot yet pause/resume safely after interruption. |
| Backup and restore | Implemented | SQLite backup, integrity validation, and atomic replacement are implemented; full app-shutdown workflow needs Windows validation. |
| Find duplicates | Partial | Exact duplicate extracted-text hashes; no perceptual image/media duplicate detection. |
| File-based search / find related files | Partial | Vector store primitives exist, but file-as-query and related-file workflows are not exposed end-to-end. |
| Multi-model cross-modal search | Not implemented | Separate prototypes exist; no unified cross-modal embedding space/workflow. |
| Search result export | Partial | CSV and JSON are implemented; TXT and HTML are not. |
| OCR for images | Prototype | Optional Tesseract adapter; installation and UI setup are not automated. |
| OCR for scanned PDFs | Not implemented | PDF text extraction does not yet fall back to OCR. |
| Archive contents (ZIP/TAR) | Not implemented | Archive traversal/extraction is not available. |
| Broad document formats | Partial | PDF/DOCX/XLSX/XLSM/PPTX via optional dependencies; RTF/ODT/EPUB and legacy Office formats remain. |
| GPU acceleration | Partial | CUDA device selection is available in some model adapters; resource-aware scheduling and end-to-end validation are missing. |
| Windows desktop experience | Partial | Basic PySide6 folder/index/search shell exists; onboarding, previews, search history, shortcuts, settings/model screens, and installer are missing. |
| Cross-platform support | Not verified | CI currently targets Windows; macOS/Linux support is not validated. |
| Performance at millions of files | Not verified | No scale benchmark or index-size/performance target has been measured. |

## Build order toward a dependable Pro-equivalent

1. **Reliability gate** — green Windows CI on Python 3.11–3.13; Windows smoke test; restore/WAL safety; index health checks.
2. **Usable document search** — metadata-only mode, property filters, hybrid lexical/semantic ranking, file-as-query, related files.
3. **Multimedia user experience** — thumbnail cache and preview pane; expose image/audio/video retrieval in the desktop UI; timestamp-aware media playback.
4. **Long-running indexing** — pause/resume, durable checkpoints, crash recovery, deletion/move detection, efficient watcher batching.
5. **Format coverage** — scanned-PDF OCR, MSG and attachment extraction, archive indexing, RTF/ODT/EPUB and additional audio/video formats.
6. **Model and language management** — guided local model installation/selection, device-memory checks, multilingual evaluation, configurable model parameters.
7. **Release engineering** — installer, update mechanism, accessibility/localization, signed builds, security and performance benchmarks.

## Reference material

- [LumiFind public feature list](https://midilli.tech/lumifind/features/)
- [LumiFind edition comparison and Pro description](https://midilli.tech/lumifind/pricing/)
- [LumiFind user guide](https://docs.midilli.tech/books/lumifind-user-guide/page/features)

This document describes observable public product capabilities only. It does not reproduce proprietary implementation details.
