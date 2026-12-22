from pathlib import Path

import pytest

from app.retrieval.resume_ingestion import (
    ingest_resume,
    load_candidates,
)


SAMPLE_DIR = Path("data/sample_resumes")


def test_load_all_sample_candidates():
    candidates = load_candidates(SAMPLE_DIR)

    assert len(candidates) == 3


def test_arun_resume_extraction():
    candidate = ingest_resume(
        SAMPLE_DIR / "arun_kumar.txt"
    )

    assert candidate.name == "Arun Kumar"
    assert candidate.experience_years == 5
    assert candidate.email == "arun.kumar@example.com"
    assert "python" in candidate.skills
    assert "django" in candidate.skills
    assert "aws" in candidate.skills


def test_priya_resume_extraction():
    candidate = ingest_resume(
        SAMPLE_DIR / "priya_sharma.txt"
    )

    assert candidate.name == "Priya Sharma"
    assert candidate.experience_years == 3
    assert "react" in candidate.skills


def test_karthik_resume_extraction():
    candidate = ingest_resume(
        SAMPLE_DIR / "karthik_raj.txt"
    )

    assert candidate.name == "Karthik Raj"
    assert candidate.experience_years == 2
    assert "flask" in candidate.skills


def test_missing_resume_raises_error():
    with pytest.raises(FileNotFoundError):
        ingest_resume(SAMPLE_DIR / "missing.txt")
