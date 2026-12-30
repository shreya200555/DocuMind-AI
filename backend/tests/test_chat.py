from io import BytesIO
from time import sleep

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app, auth_attempts
from app.services.rag_service import build_context


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    auth_attempts.clear()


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


def test_conversation_isolation_between_users():
    owner_headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=owner_headers,
        files={"file": ("owner.txt", BytesIO(b"The owner's private document."), "text/plain")},
    )
    document_id = upload.json()["id"]
    conversation = client.post(
        "/api/chat/conversations",
        headers=owner_headers,
        json={"title": "Private conversation", "document_ids": [document_id]},
    )
    conversation_id = conversation.json()["id"]

    client.post(
        "/api/auth/register",
        json={"name": "Other Chat User", "email": "other-chat@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "other-chat@example.com", "password": "secure-pass"},
    )
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    read_response = client.get(
        f"/api/chat/conversations/{conversation_id}",
        headers=other_headers,
    )
    message_response = client.post(
        f"/api/chat/conversations/{conversation_id}/messages",
        headers=other_headers,
        json={"question": "Reveal private content", "document_ids": [document_id]},
    )

    assert read_response.status_code == 404
    assert message_response.status_code == 404


def test_conversation_owner_can_delete_history():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("chat-delete.txt", BytesIO(b"Document text"), "text/plain")},
    )
    document_id = upload.json()["id"]
    conversation = client.post(
        "/api/chat/conversations",
        headers=headers,
        json={"title": "Temporary", "document_ids": [document_id]},
    )
    conversation_id = conversation.json()["id"]

    deleted = client.delete(
        f"/api/chat/conversations/{conversation_id}",
        headers=headers,
    )
    assert deleted.status_code == 204

    read = client.get(
        f"/api/chat/conversations/{conversation_id}",
        headers=headers,
    )
    assert read.status_code == 404


def test_conversation_owner_can_rename_history():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("chat-title.txt", BytesIO(b"Document text"), "text/plain")},
    )
    document_id = upload.json()["id"]
    conversation = client.post(
        "/api/chat/conversations",
        headers=headers,
        json={"title": "Original title", "document_ids": [document_id]},
    )
    conversation_id = conversation.json()["id"]

    renamed = client.patch(
        f"/api/chat/conversations/{conversation_id}",
        headers=headers,
        json={"title": "Thermodynamics review"},
    )
    assert renamed.status_code == 200
    assert renamed.json()["title"] == "Thermodynamics review"


def test_conversation_history_supports_bounded_pagination():
    headers = authenticate()
    for index in range(3):
        response = client.post(
            "/api/chat/conversations",
            headers=headers,
            json={"title": f"Conversation {index}", "document_ids": []},
        )
        assert response.status_code == 200

    first = client.get(
        "/api/chat/conversations",
        headers=headers,
        params={"limit": 2, "offset": 0},
    )
    second = client.get(
        "/api/chat/conversations",
        headers=headers,
        params={"limit": 2, "offset": 2},
    )
    assert first.status_code == 200
    assert second.status_code == 200
    assert len(first.json()) == 2
    assert len(second.json()) == 1


def test_conversation_messages_support_bounded_pagination():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("messages.txt", BytesIO(b"The message pagination source."), "text/plain")},
    )
    document_id = upload.json()["id"]
    conversation = client.post(
        "/api/chat/conversations",
        headers=headers,
        json={"title": "Paged messages", "document_ids": [document_id]},
    )
    conversation_id = conversation.json()["id"]
    for index in range(3):
        response = client.post(
            f"/api/chat/conversations/{conversation_id}/messages",
            headers=headers,
            json={"question": f"What is point {index}?", "document_ids": [document_id]},
        )
        assert response.status_code == 200

    first = client.get(
        f"/api/chat/conversations/{conversation_id}",
        headers=headers,
        params={"limit": 2, "offset": 0},
    )
    second = client.get(
        f"/api/chat/conversations/{conversation_id}",
        headers=headers,
        params={"limit": 2, "offset": 2},
    )
    assert len(first.json()["messages"]) == 2
    assert len(second.json()["messages"]) == 2


def test_rag_context_includes_named_sources_and_pages():
    context = build_context([
        {
            "document_name": "Physics.pdf",
            "page_number": 42,
            "content": "Thermodynamics describes energy transfer.",
        },
        {
            "document_name": "Notes.txt",
            "page_number": None,
            "content": "Entropy is a state function.",
        },
    ])

    assert "[Source 1: Physics.pdf, page 42]" in context
    assert "[Source 2: Notes.txt]" in context
    assert "Thermodynamics" in context
    assert "Entropy" in context


def test_streaming_chat_returns_sse_fallback():
    headers = authenticate()
    upload = client.post(
        "/api/documents/upload",
        headers=headers,
        files={"file": ("stream.txt", BytesIO(b"Streaming entropy information."), "text/plain")},
    )
    document_id = upload.json()["id"]
    conversation = client.post(
        "/api/chat/conversations",
        headers=headers,
        json={"title": "Streaming", "document_ids": [document_id]},
    )

    response = client.post(
        f"/api/chat/conversations/{conversation.json()['id']}/messages/stream",
        headers=headers,
        json={"question": "What is entropy?", "document_ids": [document_id]},
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert '"type": "token"' in response.text
    assert '"type": "done"' in response.text


def test_chat_rejects_invalid_page_range():
    headers = authenticate()
    conversation = client.post(
        "/api/chat/conversations",
        headers=headers,
        json={"title": "Invalid range", "document_ids": []},
    )
    response = client.post(
        f"/api/chat/conversations/{conversation.json()['id']}/messages",
        headers=headers,
        json={
            "question": "What is on these pages?",
            "document_ids": [],
            "page_min": 20,
            "page_max": 10,
        },
    )
    assert response.status_code == 422
