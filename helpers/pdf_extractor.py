# helpers/pdf_extractor.py

import re
import fitz  # PyMuPDF
from pathlib import Path

SECTION_HEADERS = ["abstract", "introduction", "methods", "methodology",
                   "results", "discussion", "conclusion", "references"]


def extract_text_from_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    return "\n".join(page.get_text() for page in doc)


def detect_sections(text: str) -> dict[str, str]:
    """
    Splits paper text into sections by detecting common academic headings.
    Returns a dict like { "abstract": "...", "methods": "...", ... }
    """
    sections = {}
    pattern = r"(?i)(?:^|\n)(" + "|".join(SECTION_HEADERS) + r")\b[^\n]*\n"
    matches = list(re.finditer(pattern, text))

    for i, match in enumerate(matches):
        section_name = match.group(1).lower()
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        sections[section_name] = text[start:end].strip()

    # If no sections detected, treat full text as abstract fallback
    if not sections:
        sections["full_text"] = text.strip()

    return sections


def chunk_text(text: str, chunk_size: int = 300) -> list[str]:
    """
    Splits text into ~300-token chunks (approx 4 chars per token).
    """
    max_chars = chunk_size * 4
    words = text.split()
    chunks, current = [], []
    current_len = 0

    for word in words:
        current.append(word)
        current_len += len(word) + 1
        if current_len >= max_chars:
            chunks.append(" ".join(current))
            current, current_len = [], 0

    if current:
        chunks.append(" ".join(current))

    return chunks


def process_pdf(file_path: str, paper_id: str) -> dict:
    """
    Full pipeline: extract → detect sections → chunk.
    Returns { paper_id, raw_text, sections, chunks }
    """
    raw_text = extract_text_from_pdf(file_path)
    sections = detect_sections(raw_text)
    chunks = chunk_text(raw_text)

    return {
        "paper_id": paper_id,
        "raw_text": raw_text,
        "sections": sections,
        "chunks": chunks,
        "filename": Path(file_path).name,
    }