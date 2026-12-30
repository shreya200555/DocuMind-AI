# DocuMind AI

DocuMind AI is a full-stack intelligent document assistant built for grounded retrieval, conversational AI, summarisation, quiz generation, resume analysis, and document comparison.

## Stack

- React, Vite, Tailwind CSS, Lucide React
- FastAPI, SQLAlchemy, Pydantic
- PostgreSQL in production, SQLite for local development
- PyMuPDF, python-docx
- Sentence Transformers and ChromaDB
- OpenAI-compatible chat APIs
- JWT authentication

## Local setup

```bash
cp .env.example .env
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
cd backend
uvicorn app.main:app --reload
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

The API will be available at `http://localhost:8000`, with Swagger at `http://localhost:8000/docs`.

