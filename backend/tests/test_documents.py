from io import BytesIO
from time import sleep

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app, auth_attempts


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    auth_attempts.clear()


def authenticate():
    client.post(
        "/api/auth/register",
        json={"name": "Doc User", "email": "doc@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "doc@example.com", "password": "secure-pass"},
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_upload_txt_document_and_extract_chunks():
    headers = authenticate()
    response = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("notes.txt", BytesIO(b"Chapter 1\nThermodynamics describes energy transfer."), "text/plain")},
    )
    assert response.status_code == 202
    document = response.json()
    assert document["name"] == "notes.txt"
    assert document["retry_count"] == 0

    for _ in range(20):
        detail = client.get(f"/api/documents/{document['id']}", headers=headers)
        assert detail.status_code == 200
        if detail.json()["status"] in {"ready", "failed"}:
            break
        sleep(0.05)
    assert detail.json()["status"] == "ready"


def test_document_isolated_by_user():
    owner_headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=owner_headers,
        files={"file": ("private.txt", BytesIO(b"Private content"), "text/plain")},
    )
    document_id = upload.json()["id"]

    client.post(
        "/api/auth/register",
        json={"name": "Other User", "email": "other@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "other@example.com", "password": "secure-pass"},
    )
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    detail = client.get(f"/api/documents/{document_id}", headers=other_headers)
    assert detail.status_code == 404


def test_upload_rejects_empty_file():
    headers = authenticate()
    response = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("empty.txt", BytesIO(b""), "text/plain")},
    )
    assert response.status_code == 400
    assert "empty" in response.json()["detail"].lower()


def test_upload_rejects_unsupported_format():
    headers = authenticate()
    response = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("image.png", BytesIO(b"not-a-document"), "image/png")},
    )
    assert response.status_code == 400


def test_list_documents_supports_search_and_filters():
    headers = authenticate()
    uploads = [
        ("physics-notes.txt", b"Energy and thermodynamics"),
        ("biology-notes.txt", b"Photosynthesis and plants"),
        ("physics-report.pdf", b"%PDF-1.4 test"),
    ]
    for name, content in uploads:
        response = client.post(
            "/api/documents/upload",
            headers=headers,
            files={"file": (name, BytesIO(content), "application/octet-stream")},
        )
        assert response.status_code == 202

    by_search = client.get("/api/documents", headers=headers, params={"search": "physics"})
    assert by_search.status_code == 200
    assert {item["name"] for item in by_search.json()} == {"physics-notes.txt", "physics-report.pdf"}

    by_type = client.get("/api/documents", headers=headers, params={"file_type": "txt"})
    assert by_type.status_code == 200
    assert all(item["file_type"] == "txt" for item in by_type.json())

    by_status = client.get("/api/documents", headers=headers, params={"status": "failed"})
    assert by_status.status_code == 200
    assert all(item["status"] == "failed" for item in by_status.json())
    assert any(item["name"] == "physics-report.pdf" for item in by_status.json())


def test_list_documents_supports_sorting():
    headers = authenticate()
    uploads = [
        ("zeta.txt", b"A" * 40),
        ("alpha.txt", b"B" * 20),
        ("middle.docx", b"PK\x03\x04" + b"C" * 30),
    ]
    for name, content in uploads:
        response = client.post(
            "/api/documents/upload",
            headers=headers,
            files={"file": (name, BytesIO(content), "application/octet-stream")},
        )
        assert response.status_code == 202

    by_name = client.get(
        "/api/documents",
        headers=headers,
        params={"sort_by": "name", "order": "asc"},
    )
    assert by_name.status_code == 200
    names = [item["name"] for item in by_name.json()]
    assert names == sorted(names)

    by_size = client.get(
        "/api/documents",
        headers=headers,
        params={"sort_by": "size_bytes", "order": "desc"},
    )
    assert by_size.status_code == 200
    sizes = [item["size_bytes"] for item in by_size.json()]
    assert sizes == sorted(sizes, reverse=True)


def test_list_documents_supports_bounded_pagination():
    headers = authenticate()
    for index in range(3):
        response = client.post(
            "/api/documents/upload",
            headers=headers,
            files={"file": (f"page-{index}.txt", BytesIO(f"Document {index}".encode()), "text/plain")},
        )
        assert response.status_code == 202

    first_page = client.get(
        "/api/documents",
        headers=headers,
        params={"limit": 2, "offset": 0, "sort_by": "name", "order": "asc"},
    )
    second_page = client.get(
        "/api/documents",
        headers=headers,
        params={"limit": 2, "offset": 2, "sort_by": "name", "order": "asc"},
    )
    assert first_page.status_code == 200
    assert second_page.status_code == 200
    assert len(first_page.json()) == 2
    assert len(second_page.json()) == 1


def test_owned_document_preview_returns_text_metadata():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("preview.txt", BytesIO(b"Previewable document content for testing."), "text/plain")},
    )
    document_id = upload.json()["id"]

    preview = client.get(
        f"/api/documents/{document_id}/preview",
        headers=headers,
        params={"limit": 500},
    )
    assert preview.status_code == 200
    assert preview.json()["name"] == "preview.txt"
    assert "Previewable document content" in preview.json()["preview"]
    assert preview.json()["chunk_count"] >= 1


def test_owned_document_chunks_are_page_aware_and_bounded():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("chunks.txt", BytesIO(("Chunk content. " * 220).encode()), "text/plain")},
    )
    document_id = upload.json()["id"]

    chunks = client.get(
        f"/api/documents/{document_id}/chunks",
        headers=headers,
        params={"limit": 2, "offset": 0},
    )
    assert chunks.status_code == 200
    assert len(chunks.json()) <= 2
    assert chunks.json()[0]["chunk_index"] == 0


def test_owned_document_can_be_reprocessed():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("reprocess.txt", BytesIO(b"Reprocessable document content."), "text/plain")},
    )
    document_id = upload.json()["id"]

    reprocessed = client.post(
        f"/api/documents/{document_id}/reprocess",
        headers=headers,
    )
    assert reprocessed.status_code == 202
    assert reprocessed.json()["retry_count"] >= 1


def test_cross_user_reprocessing_is_rejected():
    owner_headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=owner_headers,
        files={"file": ("owner-reprocess.txt", BytesIO(b"Private reprocessing content."), "text/plain")},
    )
    document_id = upload.json()["id"]

    client.post(
        "/api/auth/register",
        json={"name": "Other Reprocess", "email": "other-reprocess@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "other-reprocess@example.com", "password": "secure-pass"},
    )
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    response = client.post(
        f"/api/documents/{document_id}/reprocess",
        headers=other_headers,
    )
    assert response.status_code == 404


def test_upload_filename_is_sanitized():
    headers = authenticate()
    response = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("../../private.txt", BytesIO(b"Sanitized filename content"), "text/plain")},
    )
    assert response.status_code == 202
    assert response.json()["name"] == "private.txt"


def test_cross_user_preview_and_chunks_are_rejected():
    owner_headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=owner_headers,
        files={"file": ("private-preview.txt", BytesIO(b"Private preview content"), "text/plain")},
    )
    document_id = upload.json()["id"]

    client.post(
        "/api/auth/register",
        json={"name": "Other Preview", "email": "other-preview@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "other-preview@example.com", "password": "secure-pass"},
    )
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    preview = client.get(f"/api/documents/{document_id}/preview", headers=other_headers)
    chunks = client.get(f"/api/documents/{document_id}/chunks", headers=other_headers)
    assert preview.status_code == 404
    assert chunks.status_code == 404
