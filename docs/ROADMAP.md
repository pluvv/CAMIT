# CAMIT roadmap

Progress is reported by verified deliverables, not elapsed time or planned work.

## Milestone 0 — repository foundation
- [x] Repository initialized
- [x] Project metadata and development tooling configured
- [x] Architecture and privacy boundaries documented
- [ ] CI workflow and baseline tests

## Milestone 1 — application skeleton
- [ ] Launchable PySide6 desktop shell
- [ ] Typed configuration and application-data paths
- [ ] Structured logging and diagnostics
- [ ] Settings and excluded-path management
- [ ] Smoke tests on Windows

## Milestone 2 — reliable file catalogue
- [ ] File discovery with include/exclude rules
- [ ] SQLite schema and migrations
- [ ] File fingerprinting and change detection
- [ ] Incremental, resumable indexing jobs
- [ ] Pause/resume/cancel and crash recovery
- [ ] File watcher

## Milestone 3 — text search
- [ ] TXT, Markdown, PDF, DOCX, and source-code extraction
- [ ] Lexical search and result snippets
- [ ] Embedding provider interface
- [ ] Local semantic embeddings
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
- [ ] Similar/related file discovery
- [ ] Multilingual evaluation suite
- [ ] Multiple model profiles
- [ ] Export search results
- [ ] Backup and restore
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
