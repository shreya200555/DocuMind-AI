import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Document, DocumentChunk, DocumentStatus, User
from app.routers.auth import get_current_user
from app.schemas import DocumentResponse
from app.services.document_processor import (
    chunk_pages,
    extract_document,
    require_extractable_text,
    validate_upload_signature,
)
from app.services.processing_jobs import run_with_retries

router = APIRouter(prefix="/api/documents", tags=["documents"])
ALLOWED_TYPES = {"pdf", "docx", "txt"}
MAX_SIZE_BYTES = 25 * 1024 * 1024


def document_response(document: Document) -> dict:
    return {
        "id": document.id,
        "name": document.name,
        "file_type": document.file_type,
        "size_bytes": document.size_bytes,
        "status": document.status.value,
        "page_count": document.page_count,
        "error": document.error,
        "created_at": document.created_at.isoformat(),
        "retry_count": document.retry_count,
        "started_at": document.started_at.isoformat() if document.started_at else None,
        "finished_at": document.finished_at.isoformat() if document.finished_at else None,
    }


def process_document(document_id: str, path: str, file_type: str) -> None:
    from app.database import SessionLocal

    db = SessionLocal()
    try:
        document = db.query(Document).filter(Document.id == document_id).first()
        if not document:
            return
        document.status = DocumentStatus.PROCESSING
        document.started_at = datetime.utcnow()
        document.finished_at = None
        document.error = None
        db.commit()
        pages = run_with_retries(lambda: extract_document(path, file_type), max_attempts=3)
        require_extractable_text(pages)
        chunks = chunk_pages(pages)
        document.page_count = max((page.page_number or 0 for page in pages), default=0) or None
        for chunk in chunks:
            db.add(DocumentChunk(
                document_id=document.id,
                chunk_index=chunk.chunk_index,
                page_number=chunk.page_number,
                content=chunk.content,
            ))
        document.status = DocumentStatus.READY
        document.finished_at = datetime.utcnow()
        db.commit()
        try:
            from app.services.vector_store import add_document_chunks
            db.refresh(document)
            stored_chunks = db.query(DocumentChunk).filter(DocumentChunk.document_id == document.id).all()
            add_document_chunks(document.user_id, [
                {
                    "id": chunk.id,
                    "document_id": chunk.document_id,
                    "document_name": document.name,
                    "page_number": chunk.page_number,
                    "content": chunk.content,
                    "file_type": document.file_type,
                }
                for chunk in stored_chunks
            ])
        except Exception:
            pass
    except Exception as exc:
        if "document" in locals() and document:
            document.status = DocumentStatus.FAILED
            document.error = str(exc)
            document.retry_count = (document.retry_count or 0) + 1
            document.finished_at = datetime.utcnow()
            db.commit()
    finally:
        db.close()


@router.get("", response_model=list[DocumentResponse])
def list_documents(
    search: str | None = Query(default=None, max_length=255),
    file_type: str | None = Query(default=None, pattern="^(pdf|docx|txt)$"),
    document_status: str | None = Query(default=None, alias="status", pattern="^(uploading|processing|ready|failed)$"),
    sort_by: str = Query(default="created_at", pattern="^(created_at|name|size_bytes|file_type)$"),
    order: str = Query(default="desc", pattern="^(asc|desc)$"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    query = db.query(Document).filter(Document.user_id == user.id)
    if search:
        query = query.filter(Document.name.ilike(f"%{search.strip()}%"))
    if file_type:
        query = query.filter(Document.file_type == file_type)
    if document_status:
        query = query.filter(Document.status == DocumentStatus(document_status))
    sort_column = {
        "created_at": Document.created_at,
        "name": Document.name,
        "size_bytes": Document.size_bytes,
        "file_type": Document.file_type,
    }[sort_by]
    sort_expression = sort_column.asc() if order == "asc" else sort_column.desc()
    documents = query.order_by(sort_expression, Document.id.asc()).limit(limit).offset(offset).all()
    return [document_response(document) for document in documents]


@router.post("/upload", response_model=DocumentResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    original_name = Path(file.filename or "document").name
    suffix = original_name.rsplit(".", 1)[-1].lower() if "." in original_name else ""
    if suffix not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Supported formats are PDF, DOCX, and TXT")

    upload_dir = Path(settings.upload_dir) / user.id
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_path = upload_dir / f"{uuid.uuid4()}.{suffix}"

    size = 0
    first_chunk = await file.read(1024 * 1024)
    if not validate_upload_signature(suffix, first_chunk):
        raise HTTPException(status_code=400, detail="The file content does not match the selected format")
    with stored_path.open("wb") as destination:
        if first_chunk:
            size = len(first_chunk)
            if size > MAX_SIZE_BYTES:
                destination.close()
                stored_path.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail="Document exceeds the 25 MB upload limit")
            destination.write(first_chunk)
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_SIZE_BYTES:
                destination.close()
                stored_path.unlink(missing_ok=True)
                raise HTTPException(status_code=413, detail="Document exceeds the 25 MB upload limit")
            destination.write(chunk)

    if size == 0:
        stored_path.unlink(missing_ok=True)
        raise HTTPException(status_code=400, detail="The uploaded document is empty")

    document = Document(
        user_id=user.id,
        name=original_name,
        file_type=suffix,
        file_path=str(stored_path),
        size_bytes=size,
        status=DocumentStatus.UPLOADING,
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    background_tasks.add_task(process_document, document.id, str(stored_path), suffix)
    return document_response(document)


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.query(Document).filter(Document.id == document_id, Document.user_id == user.id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document_response(document)


@router.get("/{document_id}/preview")
def preview_document(
    document_id: str,
    limit: int = Query(default=4000, ge=100, le=20000),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user.id,
    ).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    chunks = db.query(DocumentChunk).filter(
        DocumentChunk.document_id == document.id,
    ).order_by(DocumentChunk.chunk_index).all()
    preview = "\n\n".join(chunk.content for chunk in chunks[:12])[:limit]
    return {
        "id": document.id,
        "name": document.name,
        "file_type": document.file_type,
        "page_count": document.page_count,
        "status": document.status.value,
        "chunk_count": len(chunks),
        "preview": preview,
    }


@router.get("/{document_id}/chunks")
def list_document_chunks(
    document_id: str,
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user.id,
    ).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    chunks = db.query(DocumentChunk).filter(
        DocumentChunk.document_id == document.id,
    ).order_by(DocumentChunk.chunk_index).limit(limit).offset(offset).all()
    return [{
        "id": chunk.id,
        "chunk_index": chunk.chunk_index,
        "page_number": chunk.page_number,
        "content": chunk.content,
    } for chunk in chunks]


@router.post("/{document_id}/reprocess", response_model=DocumentResponse, status_code=status.HTTP_202_ACCEPTED)
def reprocess_document(
    document_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.query(Document).filter(
        Document.id == document_id,
        Document.user_id == user.id,
    ).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    if not Path(document.file_path).exists():
        raise HTTPException(status_code=409, detail="The uploaded file is no longer available")

    document.status = DocumentStatus.UPLOADING
    document.error = None
    document.started_at = None
    document.finished_at = None
    document.retry_count = (document.retry_count or 0) + 1
    db.commit()
    db.refresh(document)
    background_tasks.add_task(process_document, document.id, document.file_path, document.file_type)
    return document_response(document)


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(
    document_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = db.query(Document).filter(Document.id == document_id, Document.user_id == user.id).first()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    from app.services.vector_store import delete_document as delete_document_vectors
    delete_document_vectors(user.id, document.id)
    try:
        Path(document.file_path).unlink(missing_ok=True)
    finally:
        db.delete(document)
        db.commit()
