import json

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field, model_validator
from sqlalchemy.orm import Session
from fastapi.responses import StreamingResponse

from app.database import get_db
from app.models import Conversation, Document, Message, User
from app.routers.auth import get_current_user
from app.services.rag_service import build_context, deduplicate_citations, generate_answer, retrieve_chunks
from app.services.rag_service import stream_answer
from app.services.vector_store import delete_document

router = APIRouter(prefix="/api/chat", tags=["chat"])


class ChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=4000)
    document_ids: list[str] = Field(default_factory=list)
    file_types: list[str] = Field(default_factory=list)
    page_min: int | None = Field(default=None, ge=1)
    page_max: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_page_range(self):
        if self.page_min is not None and self.page_max is not None and self.page_min > self.page_max:
            raise ValueError("page_min cannot exceed page_max")
        return self


class ConversationRequest(BaseModel):
    title: str = Field(default="New conversation", max_length=255)
    document_ids: list[str] = Field(default_factory=list)


class ConversationTitleRequest(BaseModel):
    title: str = Field(min_length=1, max_length=255)


@router.post("/conversations/{conversation_id}/messages/stream")
def stream_message(
    conversation_id: str,
    payload: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    requested_ids = set(payload.document_ids)
    document_ids = {
        document.id for document in db.query(Document).filter(
            Document.user_id == user.id,
            Document.id.in_(requested_ids),
        ).all()
    } if requested_ids else set(json.loads(conversation.document_ids))
    if not document_ids:
        raise HTTPException(status_code=400, detail="Select at least one uploaded document")

    history_rows = db.query(Message).filter(
        Message.conversation_id == conversation.id,
    ).order_by(Message.created_at).all()
    history = [{"role": message.role, "content": message.content} for message in history_rows]
    matches = retrieve_chunks(
        db,
        user.id,
        sorted(document_ids),
        payload.question,
        file_types=payload.file_types,
        page_min=payload.page_min,
        page_max=payload.page_max,
    )
    context = build_context(matches)
    citations = deduplicate_citations([{
        "document_id": match["document_id"],
        "document_name": match["document_name"],
        "page_number": match["page_number"],
        "passage": match["content"][:500],
    } for match in matches])

    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=payload.question,
        citations="[]",
    )
    db.add(user_message)
    db.commit()

    answer_parts = []
    conversation_id_value = conversation.id
    document_id_values = sorted(document_ids)
    user_id_value = user.id

    def events():
        from app.database import SessionLocal

        stream_db = SessionLocal()
        for part in stream_answer(payload.question, context, history):
            answer_parts.append(part)
            yield f"data: {json.dumps({'type': 'token', 'text': part})}\n\n"
        stream_conversation = stream_db.query(Conversation).filter(
            Conversation.id == conversation_id_value,
            Conversation.user_id == user_id_value,
        ).first()
        assistant_message = Message(
            conversation_id=conversation_id_value,
            role="assistant",
            content="".join(answer_parts),
            citations=json.dumps(citations),
        )
        stream_db.add(assistant_message)
        if stream_conversation:
            stream_conversation.document_ids = json.dumps(document_id_values)
        stream_db.commit()
        stream_db.close()
        yield f"data: {json.dumps({'type': 'done', 'citations': citations})}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")


@router.post("/conversations")
def create_conversation(
    payload: ConversationRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    owned_ids = {
        document.id for document in db.query(Document).filter(
            Document.user_id == user.id,
            Document.id.in_(payload.document_ids),
        ).all()
    } if payload.document_ids else set()
    conversation = Conversation(
        user_id=user.id,
        title=payload.title,
        document_ids=json.dumps(sorted(owned_ids)),
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return {
        "id": conversation.id,
        "title": conversation.title,
        "document_ids": json.loads(conversation.document_ids),
        "created_at": conversation.created_at.isoformat(),
    }


@router.get("/conversations")
def list_conversations(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conversations = db.query(Conversation).filter(
        Conversation.user_id == user.id,
    ).order_by(Conversation.created_at.desc()).limit(limit).offset(offset).all()
    return [{
        "id": conversation.id,
        "title": conversation.title,
        "document_ids": json.loads(conversation.document_ids),
        "created_at": conversation.created_at.isoformat(),
    } for conversation in conversations]


@router.get("/conversations/{conversation_id}")
def get_conversation(
    conversation_id: str,
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    messages = db.query(Message).filter(
        Message.conversation_id == conversation.id,
    ).order_by(Message.created_at.asc()).limit(limit).offset(offset).all()
    return {
        "id": conversation.id,
        "title": conversation.title,
        "document_ids": json.loads(conversation.document_ids),
        "messages": [{
            "id": message.id,
            "role": message.role,
            "content": message.content,
            "citations": json.loads(message.citations),
            "created_at": message.created_at.isoformat(),
        } for message in messages],
    }


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    db.delete(conversation)
    db.commit()


@router.patch("/conversations/{conversation_id}")
def update_conversation_title(
    conversation_id: str,
    payload: ConversationTitleRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    conversation.title = payload.title.strip()
    if not conversation.title:
        raise HTTPException(status_code=422, detail="Conversation title cannot be blank")
    db.commit()
    db.refresh(conversation)
    return {
        "id": conversation.id,
        "title": conversation.title,
        "document_ids": json.loads(conversation.document_ids),
        "created_at": conversation.created_at.isoformat(),
    }


@router.post("/conversations/{conversation_id}/messages")
def send_message(
    conversation_id: str,
    payload: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user.id,
    ).first()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    requested_ids = set(payload.document_ids)
    document_ids = {
        document.id for document in db.query(Document).filter(
            Document.user_id == user.id,
            Document.id.in_(requested_ids),
        ).all()
    } if requested_ids else set(json.loads(conversation.document_ids))

    if not document_ids:
        raise HTTPException(status_code=400, detail="Select at least one uploaded document")

    history_rows = db.query(Message).filter(Message.conversation_id == conversation.id).order_by(Message.created_at).all()
    history = [{"role": message.role, "content": message.content} for message in history_rows]
    matches = retrieve_chunks(
        db,
        user.id,
        sorted(document_ids),
        payload.question,
        file_types=payload.file_types,
        page_min=payload.page_min,
        page_max=payload.page_max,
    )
    context = build_context(matches)
    answer = generate_answer(payload.question, context, history)

    citations = deduplicate_citations([{
        "document_id": match["document_id"],
        "document_name": match["document_name"],
        "page_number": match["page_number"],
        "passage": match["content"][:500],
    } for match in matches])

    user_message = Message(conversation_id=conversation.id, role="user", content=payload.question, citations="[]")
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
        citations=json.dumps(citations),
    )
    db.add_all([user_message, assistant_message])
    conversation.document_ids = json.dumps(sorted(document_ids))
    db.commit()
    db.refresh(assistant_message)
    return {
        "id": assistant_message.id,
        "role": "assistant",
        "content": assistant_message.content,
        "citations": citations,
        "created_at": assistant_message.created_at.isoformat(),
    }
