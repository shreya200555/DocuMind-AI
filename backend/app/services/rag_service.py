import re
from collections import Counter

from openai import OpenAI
from sqlalchemy.orm import Session

from app.config import settings
from app.models import DocumentChunk
from app.services.vector_store import search_chunks


QUERY_STOP_WORDS = {
    "about", "can", "could", "does", "explain", "find", "from", "give",
    "please", "tell", "the", "this", "what", "when", "where", "which",
    "why", "with",
}


def normalize_query(query: str) -> str:
    words = re.findall(r"[a-z0-9]+", query.lower())
    terms = [word for word in words if word not in QUERY_STOP_WORDS]
    return " ".join(terms) or query.strip()


def keyword_search(
    db: Session,
    document_ids: list[str],
    query: str,
    limit: int = 8,
    file_types: list[str] | None = None,
    page_min: int | None = None,
    page_max: int | None = None,
) -> list[dict]:
    terms = {term.lower() for term in re.findall(r"[a-z0-9]+", query) if len(term) > 2}
    chunks = db.query(DocumentChunk).filter(DocumentChunk.document_id.in_(document_ids)).all()
    ranked = []
    for chunk in chunks:
        if file_types and chunk.document.file_type not in file_types:
            continue
        if page_min is not None and chunk.page_number is not None and chunk.page_number < page_min:
            continue
        if page_max is not None and chunk.page_number is not None and chunk.page_number > page_max:
            continue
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


def retrieve_chunks(
    db: Session,
    user_id: str,
    document_ids: list[str],
    query: str,
    file_types: list[str] | None = None,
    page_min: int | None = None,
    page_max: int | None = None,
) -> list[dict]:
    if not document_ids:
        return []
    normalized_query = normalize_query(query)
    try:
        matches = search_chunks(
            user_id,
            normalized_query,
            document_ids,
            file_types=file_types,
            page_min=page_min,
            page_max=page_max,
        )
        if matches:
            return rerank_matches(matches, query)
    except Exception:
        pass
    return rerank_matches(
        keyword_search(
            db,
            document_ids,
            normalized_query,
            file_types=file_types,
            page_min=page_min,
            page_max=page_max,
        ),
        query,
    )


def rerank_matches(matches: list[dict], query: str, limit: int = 8) -> list[dict]:
    terms = {term for term in re.findall(r"[a-z0-9]+", query.lower()) if len(term) > 2}
    ranked = []
    for match in matches:
        words = set(re.findall(r"[a-z0-9]+", match["content"].lower()))
        overlap = len(terms & words)
        distance = float(match.get("distance", 1.0))
        if distance < 0:
            distance = min(abs(distance) / max(len(terms), 1), 1.0)
        score = (overlap * 2.0) - distance
        ranked.append((score, match))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [match for _, match in ranked[:limit]]


def build_context(matches: list[dict], max_chars: int = 12000) -> str:
    sections = []
    used = 0
    for index, match in enumerate(matches, start=1):
        page = f", page {match['page_number']}" if match["page_number"] else ""
        section = f"[Source {index}: {match['document_name']}{page}]\n{match['content']}"
        if used + len(section) > max_chars:
            remaining = max_chars - used
            if remaining > 100:
                sections.append(section[:remaining])
            break
        sections.append(section)
        used += len(section) + 2
    return "\n\n".join(sections)


def deduplicate_citations(citations: list[dict], limit: int = 6) -> list[dict]:
    unique = []
    seen = set()
    for citation in citations:
        key = (
            citation.get("document_id"),
            citation.get("page_number"),
            citation.get("passage", "")[:240],
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append(citation)
        if len(unique) >= limit:
            break
    return unique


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


def build_answer_messages(question: str, context: str, history: list[dict]) -> list[dict]:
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
    return messages


def stream_answer(question: str, context: str, history: list[dict]):
    if not context.strip():
        yield "I could not find relevant information in the selected documents. "
        yield "Please rephrase the question or select a different document."
        return
    if not settings.openai_api_key:
        yield "Based only on the selected documents:\n\n"
        yield context[:4000]
        yield "\n\nConfigure an OPENAI_API_KEY for fully synthesized prose."
        return

    client = OpenAI(api_key=settings.openai_api_key)
    try:
        stream = client.chat.completions.create(
            model=settings.openai_model,
            messages=build_answer_messages(question, context, history),
            temperature=0.2,
            stream=True,
        )
        for chunk in stream:
            text = chunk.choices[0].delta.content if chunk.choices else None
            if text:
                yield text
    except Exception as exc:
        yield f"\n\nThe answer stream was interrupted: {exc}"
