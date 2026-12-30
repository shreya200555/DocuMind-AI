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
        } for chunk in chunks],
    )


def search_chunks(user_id: str, query: str, document_ids: list[str], limit: int = 8) -> list[dict]:
    if not document_ids:
        return []
    model = get_embedding_model()
    query_embedding = model.encode([query], normalize_embeddings=True).tolist()
    collection = get_client().get_collection(name=collection_name(user_id))
    result = collection.query(
        query_embeddings=query_embedding,
        n_results=min(limit, max(len(document_ids), 1) * 4),
        where={"document_id": {"$in": document_ids}},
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
