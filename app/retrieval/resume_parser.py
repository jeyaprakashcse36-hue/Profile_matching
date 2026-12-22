
import re
from pathlib import Path

from pypdf import PdfReader
from docx import Document


def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)

    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")

    return "\n".join(pages)


def extract_text_from_docx(file_path: str) -> str:
    document = Document(file_path)

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    return "\n".join(paragraphs)


def extract_text_from_txt(file_path: str) -> str:
    return Path(file_path).read_text(
        encoding="utf-8",
        errors="ignore"
    )


def parse_resume(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Resume not found: {file_path}"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":
        text = extract_text_from_pdf(str(path))

    elif extension == ".docx":
        text = extract_text_from_docx(str(path))

    elif extension == ".txt":
        text = extract_text_from_txt(str(path))

    else:
        raise ValueError(
            f"Unsupported resume format: {extension}"
        )

    if not text.strip():
        raise ValueError(
            f"No readable text found in resume: {file_path}"
        )

    return text.strip()


def extract_email(text: str) -> str | None:
    match = re.search(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        text
    )

    return match.group(0) if match else None


def extract_phone(text: str) -> str | None:
    match = re.search(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        text
    )

    return match.group(0).strip() if match else None
