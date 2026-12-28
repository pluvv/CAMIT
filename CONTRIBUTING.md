# Development guide

## Principles

1. Do not index, upload, or transmit user files without explicit user action.
2. Keep extraction, embedding, storage, retrieval, and UI layers independently testable.
3. Treat indexing as a resumable job; persist state and make operations idempotent.
4. Never silently swallow extraction failures. Record a safe, actionable diagnostic.
5. Keep optional heavyweight dependencies out of the base install.
6. Do not claim a modality is supported until its extractor, index path, search path, and tests exist.

## Local checks

```powershell
python -m pip install -e ".[dev]"
ruff check .
pytest
```

## Pull requests

- Include tests for new behaviour and regression cases.
- Document optional dependencies and expected resource use.
- Avoid committing personal documents, model weights, indexes, logs, or secrets.
- Describe manual Windows verification when OS-specific behaviour is changed.
