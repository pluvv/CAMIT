# CAMIT architecture

## High-level pipeline

```text
User interface
    |
Application services
    |
Indexing coordinator ---- Job/checkpoint store
    |
File discovery -> Type detection -> Extractors
                                  |
                           Normalized records
                                  |
                         Embedding providers
                                  |
                     Metadata + vector storage
                                  |
                           Query service
                                  |
                     Ranked results + filters
```

## Components

### Desktop shell
PySide6 owns windows, navigation, search input, filters, result presentation, and job controls. UI code must call application services rather than access the database or filesystem policy directly.

### Application services
Coordinates indexing, search, settings, exclusions, backup/restore, and diagnostics. Services are the stable boundary between the UI and infrastructure.

### Discovery and extraction
Discovery enumerates eligible paths while respecting exclusions and file-size limits. Extractors convert supported formats into normalized text, image, audio, or video records. Extraction is isolated by format so optional dependencies can be installed independently.

### Embedding providers
A provider interface hides model implementation details. Model choice is configuration, not hard-coded into the search pipeline. Heavy models should be loaded on demand and released when possible.

### Persistence
SQLite is the source of truth for file metadata, extracted records, job state, and settings. Vector storage is behind an interface so the project can choose a compact local implementation after measuring performance and memory use.

### Resource manager
A central policy controls model loading, batch sizes, worker concurrency, and memory-sensitive operations. The initial target machine class includes laptops with approximately 12 GB system RAM and 6 GB GPU VRAM; this is a constraint to benchmark, not a guarantee that every model will fit.

## Data and privacy boundaries

- Original files remain in their original locations.
- CAMIT stores derived index data in an application data directory.
- Indexing roots and exclusions are visible and editable.
- The user can pause indexing and delete an index.
- No network transfer is part of the core indexing/search path.
- Model downloads, if enabled, must be explicit and clearly identified.

## Search design

Search is a staged process:

1. Parse query and filters.
2. Retrieve candidates from lexical and/or vector indexes.
3. Apply file-type, path, date, and other filters.
4. Rank candidates using available signals.
5. Return explainable snippets and file locations.

Hybrid lexical/vector retrieval is preferred over a vector-only design because exact filenames, identifiers, and code symbols matter.

## Reliability

Indexing operations should be idempotent and checkpointed. A crash must not leave a file marked fully indexed if its extraction or embedding transaction did not complete. File changes are detected using metadata first and content hashes where needed.

## Clean-room implementation

CAMIT may implement comparable user-facing capabilities to other products, but all code, UI assets, documentation, and architecture decisions are independently authored. No proprietary source, private APIs, credentials, or protected assets are to be copied.
