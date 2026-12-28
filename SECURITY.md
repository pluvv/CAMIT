# Security and privacy notes

CAMIT is an early alpha. Treat its local index as sensitive data: extracted document text, email bodies, media metadata, transcripts, and file paths may reveal private information.

## Current boundaries

- Source files are opened read-only by the indexer.
- Core indexing and lexical search do not send content to a network service.
- Optional model adapters require local model directories and request local-only loading.
- The SQLite index is not encrypted. Use Windows account protections and full-disk encryption.
- Index only folders you are authorised to access.
- Do not run CAMIT against system folders or untrusted network shares.
- The desktop restore operation replaces the active index. Close other CAMIT processes before restoring.
- OCR and media parsers process untrusted files; keep dependencies updated and use size limits.

## Reporting a vulnerability

Do not publish sensitive exploit details in a public issue. Contact the repository maintainer privately through GitHub's repository security reporting facility if it is enabled. Otherwise, open a minimal issue asking for a private contact route without attaching sensitive payloads.

## Not a security certification

CAMIT has not undergone an independent security audit, penetration test, privacy certification, or formal threat-model review. This document describes intended behaviour, not a guarantee that all code paths have been verified.
