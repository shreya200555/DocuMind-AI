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
        json={"name": "Chat User", "email": "chat@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "chat@example.com", "password": "secure-pass"},
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_grounded_chat_returns_citations():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("physics.txt", BytesIO(
            b"The first law of thermodynamics states that energy cannot be created or destroyed."
        ), "text/plain")},
    )
    document_id = upload.json()["id"]

    conversation = client.post(
        "/api/chat/conversations",
        headers=headers,
        json={"title": "Thermodynamics", "document_ids": [document_id]},
    )
    assert conversation.status_code == 200

    response = client.post(
        f"/api/chat/conversations/{conversation.json()['id']}/messages",
        headers=headers,
        json={"question": "What does the first law state?", "document_ids": [document_id]},
    )
    assert response.status_code == 200
    assert "energy" in response.json()["content"].lower()
    assert response.json()["citations"]
    assert response.json()["citations"][0]["document_name"] == "physics.txt"


def test_chat_can_explicitly_refuse_missing_information():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("biology.txt", BytesIO(b"Plants convert light into chemical energy."), "text/plain")},
    )
    document_id = upload.json()["id"]
    conversation = client.post(
        "/api/chat/conversations",
        headers=headers,
        json={"title": "Plant study", "document_ids": [document_id]},
    )
    response = client.post(
        f"/api/chat/conversations/{conversation.json()['id']}/messages",
        headers=headers,
        json={"question": "What is the capital of Mars?", "document_ids": [document_id]},
    )
    assert response.status_code == 200
    assert "could not find relevant information" in response.json()["content"].lower()
