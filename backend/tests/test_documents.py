from io import BytesIO
from time import sleep

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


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
