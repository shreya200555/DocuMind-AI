from app.database import Base, SessionLocal, engine
from app.models import Document, DocumentChunk, DocumentStatus, User
from app.services.rag_service import keyword_search
from app.services.rag_service import rerank_matches
from app.services.rag_service import deduplicate_citations, build_context, normalize_query
from app.services.vector_store import build_metadata_filter
from app.services.auth_service import hash_password


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_keyword_retrieval_ranks_matching_chunk_first():
    db = SessionLocal()
    user = User(name="Retrieval User", email="retrieval@example.com", hashed_password=hash_password("secure-pass"))
    db.add(user)
    db.flush()
    document = Document(
        user_id=user.id,
        name="Thermodynamics.txt",
        file_type="txt",
        file_path="uploads/test.txt",
        size_bytes=100,
        status=DocumentStatus.READY,
    )
    db.add(document)
    db.flush()
    db.add_all([
        DocumentChunk(
            document_id=document.id,
            chunk_index=0,
            page_number=1,
            content="Entropy and heat are central concepts in thermodynamics.",
        ),
        DocumentChunk(
            document_id=document.id,
            chunk_index=1,
            page_number=2,
            content="The section discusses literary themes and fictional characters.",
        ),
    ])
    db.commit()

    matches = keyword_search(db, [document.id], "What is entropy in thermodynamics?", limit=2)

    assert len(matches) == 1
    assert "entropy" in matches[0]["content"].lower()
    assert matches[0]["document_name"] == "Thermodynamics.txt"
    db.close()


def test_rerank_matches_prefers_query_overlap():
    matches = [
        {
            "content": "General discussion of motion and forces.",
            "distance": 0.2,
            "document_name": "Physics.txt",
        },
        {
            "content": "Entropy and thermodynamics explain heat transfer.",
            "distance": 0.8,
            "document_name": "Thermodynamics.txt",
        },
    ]

    ranked = rerank_matches(matches, "entropy thermodynamics heat", limit=2)

    assert ranked[0]["document_name"] == "Thermodynamics.txt"


def test_build_metadata_filter_combines_document_and_page_constraints():
    metadata_filter = build_metadata_filter(
        ["doc-1", "doc-2"],
        file_types=["pdf", "docx"],
        page_min=10,
        page_max=30,
    )

    assert metadata_filter["$and"][0]["document_id"]["$in"] == ["doc-1", "doc-2"]
    assert metadata_filter["$and"][1]["file_type"]["$in"] == ["pdf", "docx"]
    assert metadata_filter["$and"][2]["page_number"]["$gte"] == 10


def test_deduplicate_citations_removes_repeated_sources():
    citations = [
        {"document_id": "doc-1", "document_name": "A.txt", "page_number": 1, "passage": "Same passage"},
        {"document_id": "doc-1", "document_name": "A.txt", "page_number": 1, "passage": "Same passage"},
        {"document_id": "doc-2", "document_name": "B.pdf", "page_number": 4, "passage": "Different passage"},
    ]

    unique = deduplicate_citations(citations)

    assert len(unique) == 2


def test_build_context_respects_character_budget():
    context = build_context([
        {"document_name": "A.txt", "page_number": 1, "content": "A" * 500},
        {"document_name": "B.txt", "page_number": 2, "content": "B" * 500},
    ], max_chars=300)

    assert len(context) <= 300
    assert "[Source 1:" in context


def test_normalize_query_removes_low_information_words():
    assert normalize_query("Please explain thermodynamics from Chapter 3")
    assert "please" not in normalize_query("Please explain thermodynamics")
    assert "thermodynamics" in normalize_query("Please explain thermodynamics")
