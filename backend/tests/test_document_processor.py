from pathlib import Path

import fitz
from docx import Document as DocxDocument
import app.services.document_processor as processor

from app.services.document_processor import (
    ExtractedPage,
    chunk_pages,
    clean_text,
    extract_document,
    require_extractable_text,
    validate_upload_signature,
)

import pytest


def test_clean_text_normalizes_whitespace():
    assert clean_text("  Thermodynamics\t \n\n\n   energy  ") == "Thermodynamics\n\nenergy"


def test_chunk_pages_preserves_page_and_overlap():
    text = "A" * 1800 + "B" * 300
    chunks = chunk_pages([ExtractedPage(page_number=3, text=text)])

    assert len(chunks) == 2
    assert all(chunk.page_number == 3 for chunk in chunks)
    assert chunks[0].chunk_index == 0
    assert chunks[1].chunk_index == 1
    assert chunks[1].content.startswith("A")


def test_extract_txt_page(tmp_path: Path):
    path = tmp_path / "notes.txt"
    path.write_text("Chapter 1\nEnergy", encoding="utf-8")

    pages = extract_document(str(path), "txt")

    assert len(pages) == 1
    assert pages[0].page_number is None
    assert pages[0].text == "Chapter 1\nEnergy"


def test_extract_pdf_preserves_page_numbers(tmp_path: Path):
    path = tmp_path / "physics.pdf"
    pdf = fitz.open()
    first = pdf.new_page()
    first.insert_text((72, 72), "First page thermodynamics")
    second = pdf.new_page()
    second.insert_text((72, 72), "Second page heat transfer")
    pdf.save(path)
    pdf.close()

    pages = extract_document(str(path), "pdf")

    assert len(pages) == 2
    assert pages[0].page_number == 1
    assert "thermodynamics" in pages[0].text
    assert pages[1].page_number == 2
    assert "heat transfer" in pages[1].text


def test_extract_docx_content_and_tables(tmp_path: Path):
    path = tmp_path / "resume.docx"
    doc = DocxDocument()
    doc.add_paragraph("Skills")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Python"
    table.rows[0].cells[1].text = "SQL"
    doc.save(path)

    pages = extract_document(str(path), "docx")

    assert len(pages) == 1
    assert "Skills" in pages[0].text
    assert "Python" in pages[0].text
    assert "SQL" in pages[0].text


def test_require_extractable_text_rejects_empty_pages():
    pages = [ExtractedPage(page_number=1, text="  "), ExtractedPage(page_number=2, text="\n")]

    with pytest.raises(ValueError, match="no extractable text"):
        require_extractable_text(pages)


def test_scanned_pdf_uses_ocr_fallback_with_page_number(tmp_path: Path, monkeypatch):
    path = tmp_path / "scanned.pdf"
    pdf = fitz.open()
    pdf.new_page()
    pdf.save(path)
    pdf.close()
    monkeypatch.setattr(processor, "ocr_page", lambda page: "Scanned thermodynamics text")

    pages = extract_document(str(path), "pdf")

    assert len(pages) == 1
    assert pages[0].page_number == 1
    assert pages[0].text == "Scanned thermodynamics text"


def test_validate_upload_signature_rejects_mismatches():
    assert validate_upload_signature("pdf", b"%PDF-1.7")
    assert validate_upload_signature("docx", b"PK\x03\x04")
    assert validate_upload_signature("txt", b"Plain text")
    assert not validate_upload_signature("pdf", b"plain text")


def test_ocr_page_returns_empty_when_disabled(monkeypatch):
    monkeypatch.setattr(processor.settings, "ocr_enabled", False)

    assert processor.ocr_page(object()) == ""
