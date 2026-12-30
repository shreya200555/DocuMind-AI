import re
from collections import Counter

from openai import OpenAI
from sqlalchemy.orm import Session

from app.config import settings
from app.models import DocumentChunk
from app.services.vector_store import search_chunks


def keyword_search(db: Session, document_ids: list[str], query: str, limit: int = 8) -> list[dict]:
    terms = {term.lower() for term in re.findall(r"[a-z0-9]+", query) if len(term) > 2}
    chunks = db.query(DocumentChunk).filter(DocumentChunk.document_id.in_(document_ids)).all()
    ranked = []
    for chunk in chunks:
        words = Counter(re.findall(r"[a-z0-9]+", chunk.content.lower()))
        score = sum(words[term] for term in terms)
        if terms and score == 0:
            continue
        ranked.append({
            "chunk_id": chunk.id,
            "content": chunk.content,
            "document_id": chunk.document_id,
            "document_name": chunk.document.name,
            "page_number": chunk.page_number,
            "distance": -score,
        })
    ranked.sort(key=lambda item: item["distance"])
    return ranked[:limit]


def retrieve_chunks(db: Session, user_id: str, document_ids: list[str], query: str) -> list[dict]:
    if not document_ids:
        return []
    try:
        matches = search_chunks(user_id, query, document_ids)
        if matches:
            return matches
    except Exception:
        pass
    return keyword_search(db, document_ids, query)


def build_context(matches: list[dict]) -> str:
    sections = []
    for index, match in enumerate(matches, start=1):
        page = f", page {match['page_number']}" if match["page_number"] else ""
        sections.append(
            f"[Source {index}: {match['document_name']}{page}]\n{match['content']}"
        )
    return "\n\n".join(sections)


def generate_answer(question: str, context: str, history: list[dict]) -> str:
    if not context.strip():
        return (
            "I could not find relevant information in the selected documents. "
            "Please rephrase the question or select a different document."
        )
    if not settings.openai_api_key:
        passages = context.split("\n\n")[:3]
        return (
            "Based only on the selected documents:\n\n"
            + "\n\n".join(passages)
            + "\n\nConfigure an OPENAI_API_KEY for a fully natural-language synthesis."
        )

    client = OpenAI(api_key=settings.openai_api_key)
    messages = [{
        "role": "system",
        "content": (
            "You are DocuMind AI. Answer only from the supplied document context. "
            "Do not invent facts. If the context does not contain the answer, state that clearly. "
            "Use Markdown and cite supporting sources as [Source N]."
        ),
    }]
    for item in history[-6:]:
        messages.append({"role": item["role"], "content": item["content"]})
    messages.append({
        "role": "user",
        "content": f"Document context:\n{context}\n\nQuestion:\n{question}",
    })
    response = client.chat.completions.create(model=settings.openai_model, messages=messages, temperature=0.2)
    return response.choices[0].message.content or "I could not generate an answer from the available context."
