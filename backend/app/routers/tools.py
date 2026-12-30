import json
import re

from fastapi import APIRouter, Depends, HTTPException, status
from openai import OpenAI
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models import Document, DocumentChunk, GeneratedQuiz, QuizQuestion, User
from app.routers.auth import get_current_user

router = APIRouter(prefix="/api/tools", tags=["document tools"])


class SummaryRequest(BaseModel):
    document_ids: list[str] = Field(min_length=1)
    type: str = Field(default="short", pattern="^(short|detailed|chapter|key_points)$")


class QuizRequest(BaseModel):
    document_ids: list[str] = Field(min_length=1)
    count: int = Field(default=10, ge=1, le=50)
    difficulty: str = Field(default="medium", pattern="^(easy|medium|hard)$")
    type: str = Field(default="multiple_choice", pattern="^(multiple_choice|true_false|short_answer|long_answer|mixed)$")


class ResumeRequest(BaseModel):
    resume_document_id: str
    job_description: str = Field(min_length=20, max_length=30000)


class CompareRequest(BaseModel):
    document_ids: list[str] = Field(min_length=2, max_length=10)


def owned_documents(db: Session, user: User, document_ids: list[str]) -> list[Document]:
    documents = db.query(Document).filter(
        Document.user_id == user.id,
        Document.id.in_(document_ids),
    ).all()
    found = {document.id for document in documents}
    if found != set(document_ids):
        raise HTTPException(status_code=404, detail="One or more documents were not found")
    return documents


def document_text(db: Session, documents: list[Document], limit: int = 18000) -> str:
    parts = []
    for document in documents:
        chunks = db.query(DocumentChunk).filter(DocumentChunk.document_id == document.id).order_by(DocumentChunk.chunk_index).all()
        for chunk in chunks:
            page = f" (page {chunk.page_number})" if chunk.page_number else ""
            parts.append(f"[{document.name}{page}] {chunk.content}")
    text = "\n\n".join(parts)
    return text[:limit]


def llm_completion(prompt: str) -> str:
    if not settings.openai_api_key:
        return ""
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {"role": "system", "content": "Use only the supplied document text. Do not invent facts."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content or ""


@router.post("/summarize")
def summarize(
    payload: SummaryRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    documents = owned_documents(db, user, payload.document_ids)
    text = document_text(db, documents)
    if not text:
        raise HTTPException(status_code=400, detail="The selected documents contain no extractable text")
    type_instruction = {
        "short": "Write a concise summary in about 150 words.",
        "detailed": "Write a detailed structured summary with headings.",
        "chapter": "Organise the summary by chapter or section.",
        "key_points": "Return important points and key terminology.",
    }[payload.type]
    generated = llm_completion(
        f"{type_instruction}\n\nDocument text:\n{text}"
    )
    if not generated:
        sentences = [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", text) if len(sentence.strip()) > 30]
        generated = " ".join(sentences[:8])
    return {"summary": generated, "source_documents": [document.name for document in documents]}


@router.post("/quiz")
def generate_quiz(
    payload: QuizRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    documents = owned_documents(db, user, payload.document_ids)
    text = document_text(db, documents)
    if not text:
        raise HTTPException(status_code=400, detail="The selected documents contain no extractable text")

    generated = llm_completion(
        f"Create {payload.count} {payload.difficulty} {payload.type} questions. "
        "Return valid JSON with keys questions; each item: question_type, question, options, correct_answer, explanation. "
        "Base every item only on this text:\n\n" + text
    )
    questions = []
    if generated:
        try:
            parsed = json.loads(generated)
            questions = parsed.get("questions", [])
        except json.JSONDecodeError:
            questions = []

    if not questions:
        sentences = [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", text) if len(sentence.strip()) > 40]
        for index, sentence in enumerate(sentences[:payload.count], start=1):
            questions.append({
                "question_type": "short_answer",
                "question": f"What key point is stated in this passage?",
                "options": [],
                "correct_answer": sentence,
                "explanation": "This answer is grounded in the uploaded document.",
            })

    quiz = GeneratedQuiz(
        user_id=user.id,
        document_ids=json.dumps(sorted(payload.document_ids)),
        title=f"{payload.difficulty.title()} practice quiz",
        difficulty=payload.difficulty,
    )
    db.add(quiz)
    db.flush()
    for item in questions:
        db.add(QuizQuestion(
            quiz_id=quiz.id,
            question_type=item.get("question_type", payload.type),
            question=item.get("question", ""),
            options=json.dumps(item.get("options", [])),
            correct_answer=str(item.get("correct_answer", "")),
            explanation=item.get("explanation", ""),
        ))
    db.commit()
    db.refresh(quiz)
    return {
        "id": quiz.id,
        "title": quiz.title,
        "difficulty": quiz.difficulty,
        "questions": [{
            "id": question.id,
            "question_type": question.question_type,
            "question": question.question,
            "options": json.loads(question.options),
            "correct_answer": question.correct_answer,
            "explanation": question.explanation,
        } for question in quiz.questions],
    }


@router.post("/resume/analyze")
def analyze_resume(
    payload: ResumeRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    resume = db.query(Document).filter(
        Document.id == payload.resume_document_id,
        Document.user_id == user.id,
    ).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume document not found")
    resume_text = document_text(db, [resume])

    resume_words = set(re.findall(r"[a-z][a-z+#.-]{1,30}", resume_text.lower()))
    job_words = set(re.findall(r"[a-z][a-z+#.-]{1,30}", payload.job_description.lower()))
    stop_words = {
        "the", "and", "with", "for", "from", "that", "this", "will", "our", "you", "your",
        "have", "has", "are", "were", "about", "work", "role", "team",
    }
    skills = sorted((resume_words & job_words) - stop_words)
    missing = sorted((job_words - resume_words) - stop_words)
    missing = [skill for skill in missing if len(skill) >= 3][:20]
    matched = [skill for skill in skills if len(skill) >= 3][:20]

    generated = llm_completion(
        "Analyse this resume against the job description. Return JSON with strengths, missing_skills, "
        "suggestions, relevant_keywords.\n\nResume:\n" + resume_text +
        "\n\nJob description:\n" + payload.job_description
    )
    if generated:
        try:
            parsed = json.loads(generated)
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass
    return {
        "strengths": ["Relevant information found in the resume text."],
        "missing_skills": missing,
        "suggestions": [
            "Add measurable achievements for relevant experience.",
            "Include keywords explicitly present in the job description.",
            "Tailor the summary and skills section to the target role.",
        ],
        "relevant_keywords": matched,
    }


@router.post("/compare")
def compare_documents(
    payload: CompareRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    documents = owned_documents(db, user, payload.document_ids)
    text = document_text(db, documents)
    if not text:
        raise HTTPException(status_code=400, detail="The selected documents contain no extractable text")

    generated = llm_completion(
        "Compare these documents. Identify similarities, differences, missing information, and contradictory statements. "
        "Return JSON with similarities, differences, missing_information, contradictions.\n\n" + text
    )
    if generated:
        try:
            parsed = json.loads(generated)
            if isinstance(parsed, dict):
                parsed["source_documents"] = [document.name for document in documents]
                return parsed
        except json.JSONDecodeError:
            pass

    document_names = [document.name for document in documents]
    return {
        "similarities": ["Both documents contain extracted textual content."],
        "differences": ["Detailed differences require additional configured LLM synthesis."],
        "missing_information": ["Configure OPENAI_API_KEY for deeper comparison."],
        "contradictions": [],
        "source_documents": document_names,
    }


@router.get("/quizzes")
def list_quizzes(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    quizzes = db.query(GeneratedQuiz).filter(
        GeneratedQuiz.user_id == user.id,
    ).order_by(GeneratedQuiz.created_at.desc()).all()
    return [{
        "id": quiz.id,
        "title": quiz.title,
        "difficulty": quiz.difficulty,
        "document_ids": json.loads(quiz.document_ids),
        "created_at": quiz.created_at.isoformat(),
        "question_count": len(quiz.questions),
    } for quiz in quizzes]


@router.get("/quizzes/{quiz_id}")
def get_quiz(
    quiz_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    quiz = db.query(GeneratedQuiz).filter(
        GeneratedQuiz.id == quiz_id,
        GeneratedQuiz.user_id == user.id,
    ).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    return {
        "id": quiz.id,
        "title": quiz.title,
        "difficulty": quiz.difficulty,
        "document_ids": json.loads(quiz.document_ids),
        "created_at": quiz.created_at.isoformat(),
        "questions": [{
            "id": question.id,
            "question_type": question.question_type,
            "question": question.question,
            "options": json.loads(question.options),
            "correct_answer": question.correct_answer,
            "explanation": question.explanation,
        } for question in quiz.questions],
    }


@router.delete("/quizzes/{quiz_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quiz(
    quiz_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    quiz = db.query(GeneratedQuiz).filter(
        GeneratedQuiz.id == quiz_id,
        GeneratedQuiz.user_id == user.id,
    ).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")
    db.delete(quiz)
    db.commit()
