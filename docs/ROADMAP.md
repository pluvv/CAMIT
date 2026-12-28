# CAMIT roadmap

Progress is reported by verified deliverables, not elapsed time or planned work.

## Milestone 0 — repository foundation
- [x] Repository initialized
- [x] Project metadata and development tooling configured
- [x] Architecture and privacy boundaries documented
- [x] CI workflow and baseline tests (Windows, Python 3.11–3.13)

## Milestone 1 — application skeleton
- [x] Launchable PySide6 desktop shell
- [x] Typed configuration and application-data paths
- [x] File logging and basic diagnostics
- [x] Persistent indexed-folder settings
- [ ] Smoke tests on Windows

## Milestone 2 — reliable file catalogue
- [x] File discovery with explicit exclusions and generated-directory defaults
- [x] Initial SQLite catalogue schema
- [x] Size/mtime change detection and content hashes
- [x] Incremental skip-unchanged indexing (pause/resume/checkpoint recovery remains open)
- [ ] Pause/resume/cancel and crash recovery
- [x] Polling file watcher and CLI watch command
- [ ] Event-driven watcher, deletion reconciliation, and desktop watcher controls

## Milestone 3 — text search
- [x] TXT, Markdown, HTML/XML, JSON/notebooks, source-code, PDF/DOCX, and XLSX/XLSM extraction (optional extras for office formats)
- [x] SQLite FTS5 full-text search and snippets
- [x] Embedding provider interface and optional local-only SentenceTransformers adapter
- [x] Local semantic vector storage and cosine retrieval prototype (desktop integration/benchmarking remains open)
- [ ] Hybrid retrieval and filters

## Milestone 4 — visual search
- [x] Image metadata extraction (dimensions, format, safe EXIF subset)
- [x] Optional local OCR adapter for image files (Tesseract required)
- [x] Local CLIP image embedding/search API and CLI prototype
- [ ] Thumbnail cache and desktop visual-result UI
- [ ] End-to-end visual retrieval evaluation

## Milestone 5 — audio and video
- [x] Optional local faster-whisper transcription adapter
- [x] CLI transcript indexing into the text search index
- [x] Local CLIP video-frame sampling and vector retrieval prototype
- [ ] Video metadata and audio extraction pipeline
- [ ] Desktop transcript/frame result UI and evaluation

## Milestone 6 — advanced workflows
- [x] Exact duplicate extracted-text detection
- [ ] Perceptual/semantic related-file discovery
- [ ] Multilingual evaluation suite
- [ ] Multiple model profiles
- [x] Export search results (CSV/JSON)
- [x] SQLite backup and validated restore
- [ ] Index health and repair

## Milestone 7 — release hardening
- [ ] Resource benchmarks on target hardware
- [ ] Windows installer and upgrade path
- [ ] Accessibility and keyboard navigation
- [ ] Security/privacy review
- [ ] End-to-end regression suite
- [ ] Feature-by-feature comparison against independently verified requirements

## Definition of done

A feature is complete only when implementation, automated tests, failure handling, user-facing controls, and documentation are present. Platform-specific features also require manual verification on Windows.
