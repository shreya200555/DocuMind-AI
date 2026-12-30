# Advanced Features

## OCR

Scanned PDF pages are rasterized and passed to Tesseract OCR when embedded PDF text is empty. OCR is configurable through `OCR_ENABLED` and `TESSERACT_CMD`. Processing failures remain isolated to the affected page or document, and page numbers are preserved.

## Advanced retrieval

The RAG pipeline combines per-user ChromaDB retrieval with keyword fallback and lexical reranking. Metadata filters support document IDs, file types, and page ranges. Retrieved context is bounded and source passages are deduplicated before chat responses.

## Streaming chat

Chat answers can be delivered as Server-Sent Events. The frontend progressively renders token events, exposes stop-generation controls, and receives final citation metadata through a done event.

## Background processing

Document jobs track upload, processing, ready, and failed states. Processing retries extraction through a bounded retry helper and records timestamps and retry counts. Owners can manually reprocess documents while the original file remains available.

## Deployment and operations

Docker Compose provides PostgreSQL, the FastAPI backend, and the production frontend. Persistent volumes isolate database and document/vector data. Readiness and health endpoints support container orchestration.

## Verification

The repository includes backend unit and API tests, frontend component tests, Playwright Chromium journeys, migration-head validation, deployment configuration checks, and CI workflows for test and build verification.
