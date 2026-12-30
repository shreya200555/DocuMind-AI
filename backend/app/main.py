import uuid
import time
import logging
from collections import defaultdict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routers.auth import router as auth_router
from app.routers.documents import router as documents_router
from app.routers.chat import router as chat_router
from app.routers.tools import router as tools_router
from sqlalchemy import text

logger = logging.getLogger("documind.api")

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description="Intelligent document understanding and grounded conversational AI.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response


auth_attempts = defaultdict(list)


@app.middleware("http")
async def auth_rate_limit(request, call_next):
    if request.url.path in {"/api/auth/login", "/api/auth/register", "/api/auth/change-password"}:
        key = request.client.host if request.client else "unknown"
        now = time.time()
        timestamps = [stamp for stamp in auth_attempts[key] if now - stamp < 60]
        timestamps.append(now)
        auth_attempts[key] = timestamps
        if len(timestamps) > 20:
            from fastapi.responses import JSONResponse
            return JSONResponse(status_code=429, content={"detail": "Too many authentication attempts"})
    return await call_next(request)


@app.middleware("http")
async def add_request_id(request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


@app.middleware("http")
async def request_logging(request, call_next):
    started = time.time()
    response = await call_next(request)
    duration_ms = round((time.time() - started) * 1000, 2)
    logger.info(
        "request",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status": response.status_code,
            "duration_ms": duration_ms,
            "request_id": response.headers.get("X-Request-ID", ""),
        },
    )
    return response
app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(tools_router)


@app.get("/api/health")
def health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        database_status = "ok"
    except Exception:
        database_status = "unavailable"
    return {
        "status": "ok" if database_status == "ok" else "degraded",
        "app": settings.app_name,
        "database": database_status,
    }


@app.get("/api/readyz")
def readiness():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"ready": True}
    except Exception:
        return {"ready": False}

