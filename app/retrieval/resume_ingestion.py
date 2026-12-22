import re
from pathlib import Path

from app.models.candidate import CandidateProfile
from app.retrieval.resume_parser import (
    parse_resume,
    extract_email,
    extract_phone,
)
from app.tools.requirement_extractor import KNOWN_SKILLS


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def extract_candidate_name(text: str, file_path: Path) -> str:
    match = re.search(
        r"(?im)^\s*Name\s*:\s*(.+?)\s*$",
        text
    )
    if match:
        return match.group(1).strip()

    return file_path.stem.replace("_", " ").title()


def extract_experience(text: str) -> float:
    patterns = [
        r"(?i)\bExperience\s*:\s*(\d+(?:\.\d+)?)\s*(?:years?|yrs?)\b",
        r"(?i)\b(\d+(?:\.\d+)?)\s*\+?\s*(?:years?|yrs?)\s+"
        r"(?:of\s+)?(?:relevant\s+)?experience\b",
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return float(match.group(1))

    return 0.0


def extract_skills(text: str) -> list[str]:
    skills_match = re.search(
        r"(?im)^\s*Skills\s*:\s*(.+?)\s*$",
        text
    )

    if not skills_match:
        return []

    skills_text = skills_match.group(1).lower()
    matched = []

    for skill in KNOWN_SKILLS:
        if re.search(
            rf"(?<![a-z0-9]){re.escape(skill)}(?![a-z0-9])",
            skills_text
        ):
            matched.append(skill)

    return matched


def extract_education(text: str) -> list[str]:
    match = re.search(
        r"(?im)^\s*Education\s*:\s*(.+?)\s*$",
        text
    )
    return [match.group(1).strip()] if match else []


def ingest_resume(file_path: str | Path) -> CandidateProfile:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Resume not found: {path}")

    if path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported resume format: {path.suffix}"
        )

    text = parse_resume(str(path)).lstrip("\ufeff")

    candidate_id = path.stem.upper()

    return CandidateProfile(
        candidate_id=candidate_id,
        name=extract_candidate_name(text, path),
        email=extract_email(text),
        phone=extract_phone(text),
        skills=extract_skills(text),
        experience_years=extract_experience(text),
        education=extract_education(text),
        resume_path=str(path.resolve()),
        resume_text=text,
    )


def load_candidates(
    directory: str | Path = "data/sample_resumes",
) -> list[CandidateProfile]:
    resume_directory = Path(directory)

    if not resume_directory.exists():
        raise FileNotFoundError(
            f"Resume directory not found: {resume_directory}"
        )

    candidates = []

    for path in sorted(resume_directory.iterdir()):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            candidates.append(ingest_resume(path))

    return candidates
