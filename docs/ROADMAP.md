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
- [ ] File watcher

## Milestone 3 — text search
- [x] TXT, Markdown, HTML/XML, JSON/notebooks, source-code, PDF/DOCX, and XLSX/XLSM extraction (optional extras for office formats)
- [x] SQLite FTS5 full-text search and snippets
- [x] Embedding provider interface and optional local-only SentenceTransformers adapter
- [x] Local semantic vector storage and cosine retrieval prototype (desktop integration/benchmarking remains open)
- [ ] Hybrid retrieval and filters

## Milestone 4 — visual search
- [ ] Image metadata and thumbnail pipeline
- [ ] OCR integration
- [ ] Image embedding provider
- [ ] Natural-language image search

## Milestone 5 — audio and video
- [ ] Audio transcription provider
- [ ] Transcript indexing and semantic search
- [ ] Video metadata and audio extraction
- [ ] Configurable frame sampling and visual indexing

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
