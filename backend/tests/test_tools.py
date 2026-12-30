from io import BytesIO

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app, auth_attempts


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    auth_attempts.clear()


def authenticate_and_upload(*documents):
    client.post(
        "/api/auth/register",
        json={"name": "Tools User", "email": "tools@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "tools@example.com", "password": "secure-pass"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
    ids = []
    for name, content in documents:
        response = client.post(
            "/api/documents/upload",
            headers=headers,
            files={"file": (name, BytesIO(content.encode()), "text/plain")},
        )
        ids.append(response.json()["id"])
    return headers, ids


def test_summary_and_quiz_generation():
    headers, ids = authenticate_and_upload(
        ("study.txt", "Photosynthesis converts light energy into chemical energy. Plants store glucose."),
    )
    summary = client.post(
        "/api/tools/summarize",
        headers=headers,
        json={"document_ids": ids, "type": "key_points"},
    )
    assert summary.status_code == 200
    assert summary.json()["summary"]

    quiz = client.post(
        "/api/tools/quiz",
        headers=headers,
        json={"document_ids": ids, "count": 2, "difficulty": "easy", "type": "short_answer"},
    )
    assert quiz.status_code == 200
    assert len(quiz.json()["questions"]) >= 1


def test_resume_and_document_comparison():
    headers, ids = authenticate_and_upload(
        ("resume.txt", "Education: Computer Science. Skills: Python, SQL, React."),
        ("paper.txt", "Python and SQL are used for data analysis. React supports web interfaces."),
    )
    resume = client.post(
        "/api/tools/resume/analyze",
        headers=headers,
        json={
            "resume_document_id": ids[0],
            "job_description": "We need Python, SQL, Docker and cloud experience.",
        },
    )
    assert resume.status_code == 200
    assert "missing_skills" in resume.json()

    comparison = client.post(
        "/api/tools/compare",
        headers=headers,
        json={"document_ids": ids},
    )
    assert comparison.status_code == 200
    assert len(comparison.json()["source_documents"]) == 2


def test_tool_endpoints_reject_unowned_documents():
    owner_headers, ids = authenticate_and_upload(
        ("owner.txt", "Private resume with Python and SQL experience."),
        ("owner-paper.txt", "Private analysis of Python and SQL."),
    )

    client.post(
        "/api/auth/register",
        json={"name": "Other Tools User", "email": "other-tools@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "other-tools@example.com", "password": "secure-pass"},
    )
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    resume = client.post(
        "/api/tools/resume/analyze",
        headers=other_headers,
        json={
            "resume_document_id": ids[0],
            "job_description": "We need Python, SQL, Docker and cloud experience.",
        },
    )
    assert resume.status_code == 404

    comparison = client.post(
        "/api/tools/compare",
        headers=other_headers,
        json={"document_ids": ids},
    )
    assert comparison.status_code == 404


def test_quiz_history_can_be_listed_and_deleted():
    headers, ids = authenticate_and_upload(
        ("quiz-history.txt", "Photosynthesis converts light energy into chemical energy."),
    )
    quiz = client.post(
        "/api/tools/quiz",
        headers=headers,
        json={"document_ids": ids, "count": 1, "difficulty": "easy", "type": "short_answer"},
    )
    assert quiz.status_code == 200
    quiz_id = quiz.json()["id"]

    listed = client.get("/api/tools/quizzes", headers=headers)
    assert listed.status_code == 200
    assert any(item["id"] == quiz_id for item in listed.json())

    deleted = client.delete(f"/api/tools/quizzes/{quiz_id}", headers=headers)
    assert deleted.status_code == 204

    listed_after = client.get("/api/tools/quizzes", headers=headers)
    assert all(item["id"] != quiz_id for item in listed_after.json())


def test_owned_quiz_can_be_reopened_by_id():
    headers, ids = authenticate_and_upload(
        ("quiz-detail.txt", "Light energy is converted into chemical energy in plants."),
    )
    created = client.post(
        "/api/tools/quiz",
        headers=headers,
        json={"document_ids": ids, "count": 1, "difficulty": "medium", "type": "multiple_choice"},
    )
    quiz_id = created.json()["id"]

    detail = client.get(f"/api/tools/quizzes/{quiz_id}", headers=headers)
    assert detail.status_code == 200
    assert detail.json()["id"] == quiz_id
    assert len(detail.json()["questions"]) >= 1


def test_quiz_rejects_excessive_question_count():
    headers, ids = authenticate_and_upload(
        ("quiz-limit.txt", "Practice material for a bounded quiz."),
    )
    response = client.post(
        "/api/tools/quiz",
        headers=headers,
        json={"document_ids": ids, "count": 51, "difficulty": "medium", "type": "mixed"},
    )
    assert response.status_code == 422


def test_resume_rejects_short_job_description():
    headers, ids = authenticate_and_upload(
        ("resume-validation.txt", "Python and SQL experience."),
    )
    response = client.post(
        "/api/tools/resume/analyze",
        headers=headers,
        json={"resume_document_id": ids[0], "job_description": "Python role"},
    )
    assert response.status_code == 422
