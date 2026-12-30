# Testing Guide

## Backend tests

Run all FastAPI, SQLAlchemy, processing, retrieval, and security tests:

```powershell
cd backend
python -m pytest -q
```

Run focused suites:

```powershell
python -m pytest tests/test_auth.py -q
python -m pytest tests/test_documents.py -q
python -m pytest tests/test_chat.py -q
python -m pytest tests/test_tools.py -q
python -m pytest tests/test_document_processor.py -q
python -m pytest tests/test_retrieval.py -q
```

## Frontend tests

Run the Vitest component suite:

```powershell
cd frontend
npm test
```

Build the production bundle:

```powershell
npm run build
```

Run Chromium end-to-end smoke journeys:

```powershell
npx playwright install chromium
npm run test:e2e
```

## Test coverage areas

- Authentication and password changes
- JWT and bearer-token rejection
- Per-user document isolation
- Upload validation and processing
- PDF, DOCX, and TXT extraction
- Text cleaning and overlap chunking
- Document search, filters, sorting, and pagination
- Conversation ownership and history pagination
- RAG context and citation formatting
- Keyword retrieval fallback
- Resume and comparison ownership
- Quiz generation, history, detail, and deletion
- Accessible reusable frontend components
- Theme persistence and document upload controls
- OCR fallback page preservation
- Metadata-aware retrieval and page constraints
- Streaming SSE chat token/done events
- Account deletion and authentication cleanup

## Verification rule

No milestone is complete until its focused tests pass and the repository diff is reviewed before commit.
