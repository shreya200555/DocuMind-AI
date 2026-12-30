from functools import lru_cache

import chromadb
from chromadb.config import Settings

from app.config import settings


@lru_cache(maxsize=1)
def get_embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.embedding_model)


@lru_cache(maxsize=1)
def get_client():
    return chromadb.PersistentClient(path=settings.chroma_dir, settings=Settings(anonymized_telemetry=False))


def collection_name(user_id: str) -> str:
    safe = "".join(character if character.isalnum() else "_" for character in user_id).lower()
    return f"user_{safe[:50]}"


def build_metadata_filter(document_ids: list[str], file_types: list[str] | None = None, page_min: int | None = None, page_max: int | None = None) -> dict:
    conditions = [{"document_id": {"$in": document_ids}}]
    if file_types:
        conditions.append({"file_type": {"$in": file_types}})
    if page_min is not None:
        conditions.append({"page_number": {"$gte": page_min}})
    if page_max is not None:
        conditions.append({"page_number": {"$lte": page_max}})
    if len(conditions) == 1:
        return conditions[0]
    return {"$and": conditions}


def add_document_chunks(user_id: str, chunks: list[dict]) -> None:
    if not chunks:
        return
    model = get_embedding_model()
    embeddings = model.encode([chunk["content"] for chunk in chunks], normalize_embeddings=True).tolist()
    collection = get_client().get_or_create_collection(
        name=collection_name(user_id),
        metadata={"hnsw:space": "cosine"},
    )
    collection.add(
        ids=[chunk["id"] for chunk in chunks],
        embeddings=embeddings,
        documents=[chunk["content"] for chunk in chunks],
        metadatas=[{
            "document_id": chunk["document_id"],
            "document_name": chunk["document_name"],
            "page_number": chunk["page_number"] if chunk["page_number"] is not None else 0,
            "file_type": chunk.get("file_type", ""),
        } for chunk in chunks],
    )


def search_chunks(
    user_id: str,
    query: str,
    document_ids: list[str],
    limit: int = 8,
    file_types: list[str] | None = None,
    page_min: int | None = None,
    page_max: int | None = None,
) -> list[dict]:
    if not document_ids:
        return []
    model = get_embedding_model()
    query_embedding = model.encode([query], normalize_embeddings=True).tolist()
    collection = get_client().get_collection(name=collection_name(user_id))
    result = collection.query(
        query_embeddings=query_embedding,
        n_results=min(limit, max(len(document_ids), 1) * 4),
        where=build_metadata_filter(document_ids, file_types, page_min, page_max),
        include=["documents", "metadatas", "distances"],
    )
    matches = []
    for ids, documents, metadatas, distances in zip(
        result["ids"], result["documents"], result["metadatas"], result["distances"]
    ):
        for chunk_id, content, metadata, distance in zip(ids, documents, metadatas, distances):
            matches.append({
                "chunk_id": chunk_id,
                "content": content,
                "document_id": metadata["document_id"],
                "document_name": metadata["document_name"],
                "page_number": metadata["page_number"] or None,
                "distance": distance,
            })
    return matches


def delete_document(user_id: str, document_id: str) -> None:
    try:
        collection = get_client().get_collection(name=collection_name(user_id))
        result = collection.get(where={"document_id": document_id}, include=[] )
        if result["ids"]:
            collection.delete(ids=result["ids"])
    except Exception:
        return
