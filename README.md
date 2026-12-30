# DocuMind AI

DocuMind AI is a production-oriented document intelligence platform for grounded retrieval, conversational AI, summarisation, quiz generation, resume analysis, and document comparison.

## Features

- Secure JWT registration and login
- PDF, DOCX, and TXT drag-and-drop uploads
- Upload limits, processing states, document deletion, and per-user isolation
- Page-aware extraction and overlap chunking
- Sentence Transformer embeddings with ChromaDB retrieval
- Conversational RAG with follow-up history and source passages
- Short, detailed, chapter, and key-point summaries
- Multiple-choice, true/false, short-answer, long-answer, and mixed quizzes
- Resume-to-job-description analysis
- Multi-document comparison
- Responsive warm ivory/lavender SaaS interface
- Light and dark themes

## Architecture

```text
frontend/
  src/
    App.jsx              Application routes and UI
    api.js               API client
    styles.css           Tailwind component system

backend/
  app/
    main.py              FastAPI composition root
    config.py            Environment configuration
    database.py          SQLAlchemy engine/session
    models.py            Relational entities
    routers/             Auth, document, chat, and tool APIs
    services/            Auth, extraction, chunking, RAG, embeddings
  tests/                 Focused API and document tests
```

## Technology stack

- React 18, Vite, Tailwind CSS, Lucide React, Recharts
- FastAPI, SQLAlchemy 2, Pydantic 2
- SQLite locally and PostgreSQL for production
- PyMuPDF and python-docx
- Sentence Transformers and ChromaDB
- OpenAI-compatible chat completion APIs
- bcrypt and JWT

## Local setup

### Backend

```powershell
cd D:\only_for_commit
copy .env.example .env
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd backend
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`; Swagger is at `http://localhost:8000/docs`.

### Frontend

```powershell
cd D:\only_for_commit\frontend
npm install
npm run dev
```

The UI runs at `http://localhost:5173`.

## Docker Compose

```powershell
copy .env.example .env
docker compose up --build
```

This starts PostgreSQL, the FastAPI backend, and the production frontend. The backend image includes Tesseract OCR support.

### Database migrations

From the backend directory:

```powershell
alembic upgrade head
alembic revision --autogenerate -m "describe schema change"
```

## Environment configuration

Copy `.env.example` to `.env` and configure:

- `SECRET_KEY`: long random JWT signing secret
- `DATABASE_URL`: SQLite or PostgreSQL URL
- `OPENAI_API_KEY`: optional; enables natural-language synthesis
- `OPENAI_MODEL`: chat model name
- `EMBEDDING_MODEL`: Sentence Transformer model
- `CHROMA_DIR`: persistent vector storage
- `UPLOAD_DIR`: private upload root
- `CORS_ORIGINS`: permitted frontend origins

Never commit `.env` or credentials.

For PostgreSQL:

```env
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/documind
```

## RAG pipeline

1. Upload a PDF, DOCX, or TXT file.
2. Extract text while preserving PDF page metadata.
3. Clean text and create overlapping chunks.
4. Store chunks in SQLAlchemy and generate Sentence Transformer embeddings.
5. Persist embeddings in a per-user ChromaDB collection.
6. Verify document ownership before chat retrieval.
7. Embed the question, retrieve relevant chunks, and rank matches.
8. Construct context and ask the LLM to answer with source labels.
9. Return citations containing document name, page, and supporting passage.

If the selected context contains no relevant passage, the API explicitly refuses to answer rather than inventing information. Without `OPENAI_API_KEY`, grounded extractive fallback responses remain available.

## API overview

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `GET|POST /api/documents`
- `GET|DELETE /api/documents/{id}`
- `POST /api/documents/upload`
- `POST /api/chat/conversations`
- `GET /api/chat/conversations`
- `GET /api/chat/conversations/{id}`
- `POST /api/chat/conversations/{id}/messages`
- `POST /api/tools/summarize`
- `POST /api/tools/quiz`
- `POST /api/tools/resume/analyze`
- `POST /api/tools/compare`
- `GET /api/health`

## Testing

```powershell
cd D:\only_for_commit\backend
python -m pytest -q
```

The tests cover authentication, upload and isolation, grounded chat, refusal behavior, summaries, quizzes, resume analysis, and document comparison.

```powershell
cd D:\only_for_commit\frontend
npm run build
```

## Screenshots

Add screenshots of the dashboard, document library, chat, quiz studio, resume analyser, comparison, and dark mode here.

## Publishing

GitHub repository: `https://github.com/shreya200555/DocuMind-AI`

Create the repository on GitHub, then publish:

```powershell
git remote add origin https://github.com/shreya200555/DocuMind-AI.git
git branch -M main
git push -u origin main
```

## Future improvements

- Celery or Redis background job workers
- Streaming LLM responses
- OCR for scanned PDFs
- DOCX page approximation
- Re-ranking models
- Conversation export
- Team workspaces and role-based access
- S3-compatible object storage

