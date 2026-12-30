import re
from dataclasses import dataclass
from pathlib import Path

import fitz
from docx import Document as DocxDocument
from PIL import Image
import pytesseract

from app.config import settings


MAX_CHARS = 1800
OVERLAP_CHARS = 220


@dataclass
class ExtractedPage:
    page_number: int
    text: str


@dataclass
class DocumentChunk:
    chunk_index: int
    page_number: int | None
    content: str


def ocr_page(page: fitz.Page) -> str:
    if not settings.ocr_enabled:
        return ""
    if settings.tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
    try:
        pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        image = Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples)
        return clean_text(pytesseract.image_to_string(image))
    except Exception as exc:
        if isinstance(exc, pytesseract.TesseractNotFoundError):
            return ""
        return ""


def clean_text(text: str) -> str:
    text = text.replace("\u00a0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_document(path: str, file_type: str) -> list[ExtractedPage]:
    suffix = file_type.lower().lstrip(".")
    if suffix == "pdf":
        pages = []
        with fitz.open(path) as pdf:
            for page_index in range(pdf.page_count):
                page = pdf.load_page(page_index)
                page_text = clean_text(page.get_text("text"))
                if not page_text:
                    page_text = ocr_page(page)
                pages.append(ExtractedPage(page_index + 1, page_text))
        return pages

    if suffix == "docx":
        doc = DocxDocument(path)
        parts = []
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                parts.append(paragraph.text.strip())
        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text.strip() for cell in row.cells))
        return [ExtractedPage(None, clean_text("\n".join(parts)))]

    if suffix == "txt":
        text = clean_text(Path(path).read_text(encoding="utf-8", errors="replace"))
        return [ExtractedPage(None, text)]

    raise ValueError(f"Unsupported document type: {file_type}")


def chunk_pages(pages: list[ExtractedPage]) -> list[DocumentChunk]:
    chunks = []
    chunk_index = 0
    for page in pages:
        if not page.text:
            continue
        start = 0
        while start < len(page.text):
            end = min(start + MAX_CHARS, len(page.text))
            content = clean_text(page.text[start:end])
            if content:
                chunks.append(DocumentChunk(chunk_index, page.page_number, content))
                chunk_index += 1
            if end >= len(page.text):
                break
            start = max(end - OVERLAP_CHARS, start + 1)
    return chunks


def require_extractable_text(pages: list[ExtractedPage]) -> None:
    if not any(page.text.strip() for page in pages):
        raise ValueError("The document contains no extractable text")


def validate_upload_signature(file_type: str, header: bytes) -> bool:
    suffix = file_type.lower().lstrip(".")
    if suffix == "pdf":
        return header.startswith(b"%PDF-")
    if suffix == "docx":
        return header.startswith(b"PK\x03\x04")
    if suffix == "txt":
        return b"\x00" not in header
    return False
