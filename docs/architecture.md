# DocuMind AI Architecture

## Runtime overview

DocuMind AI uses a React single-page application in front of a modular FastAPI backend. The relational database stores users, documents, chunks, conversations, messages, and generated assessments. ChromaDB stores vector representations for semantic retrieval.

```text
Browser
  -> React/Vite UI
  -> FastAPI REST API
      -> JWT authentication
      -> SQLAlchemy repositories
      -> Document processor
      -> ChromaDB vector store
      -> OpenAI-compatible LLM
```

## Frontend

The frontend is organized into route-level product pages and reusable components:

- Landing, login, and registration
- Dashboard and document library
- AI chat workspace
- Quiz studio
- Resume analyser
- Document comparison
- Profile and appearance settings

Shared components cover document cards, search, uploads, citations, result panels, previews, and quiz cards.

## Backend modules

- `routers/auth.py`: registration, login, profile updates, password changes
- `routers/documents.py`: upload, processing status, filtering, sorting, preview, chunks, deletion
- `routers/chat.py`: conversations, message history, grounded chat, and ownership
- `routers/tools.py`: summaries, quizzes, resume analysis, and comparisons
- `services/document_processor.py`: text extraction and chunking
- `services/vector_store.py`: embeddings and ChromaDB retrieval
- `services/rag_service.py`: context construction and answer generation

## Data flow

1. A user uploads a PDF, DOCX, or TXT file.
2. The processor extracts text and PDF page metadata.
3. Text is cleaned and split into overlapping chunks.
4. Chunk metadata and text are stored in SQLAlchemy.
5. Ready chunks are embedded and stored in a per-user Chroma collection.
6. Chat requests verify document ownership.
7. Relevant chunks are retrieved and converted into labeled context.
8. The LLM receives only that context and the question.
9. The API returns a Markdown answer and supporting citations.

## Security boundaries

- Passwords use bcrypt hashes.
- API access uses short-lived bearer-JWT authentication.
- Document and conversation queries require a matching user ID.
- Vector collections are partitioned by user.
- Upload types and sizes are validated.
- Files and database rows are removed together during deletion.

## Advanced processing

- Scanned PDF pages use OCR when embedded text is empty.
- OCR failures leave a page unindexed rather than crashing the document job.
- Processing jobs record start, finish, retry, and error state.
- Retryable extraction failures run through a bounded retry helper.
- Chat can stream Server-Sent Events and persist the completed assistant message.
- Retrieval supports document and page metadata constraints plus lexical reranking.
