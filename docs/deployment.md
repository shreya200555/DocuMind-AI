# Deployment Guide

## Environment requirements

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+ for production
- Persistent storage for uploads and ChromaDB
- An OpenAI-compatible API key for full LLM synthesis

## Backend

Install dependencies and run migrations:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Set `SECRET_KEY` to a high-entropy production secret. Configure PostgreSQL and CORS origins explicitly.

## Frontend

```powershell
cd frontend
npm install
npm run build
```

Serve `frontend/dist` with a static host or reverse proxy. Set `VITE_API_URL` before building if the API is hosted on another origin.

## Production storage

- Store uploads outside ephemeral application containers.
- Persist ChromaDB between deployments.
- Back up PostgreSQL and the upload/vector volumes.
- Use HTTPS and a secrets manager.

## Docker Compose

The repository includes backend/frontend Dockerfiles and `docker-compose.yml`.

```powershell
copy .env.example .env
docker compose up --build
```

Services:

- Frontend: `http://localhost`
- Backend: `http://localhost:8000`
- PostgreSQL: internal Compose service

The backend image includes Tesseract OCR. Upload and ChromaDB storage are persisted through the `document_data` volume.

Set production values before deployment:

```text
POSTGRES_PASSWORD=<strong password>
SECRET_KEY=<high entropy secret>
OPENAI_API_KEY=<provider key>
```

## Suggested release checks

1. Run backend tests.
2. Run frontend tests and build.
3. Apply database migrations.
4. Start the backend.
5. Verify `/api/health`.
6. Verify authentication and one upload/chat flow.
7. Review CORS and credentials.
