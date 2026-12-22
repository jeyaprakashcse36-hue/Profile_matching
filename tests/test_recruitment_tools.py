import pytest

from app.tools.recruitment_tools import (
    compare_candidates,
    generate_interview_questions,
    extract_requirements_tool,
)


def test_compare_two_candidates():
    result = compare_candidates(["ARUN_KUMAR", "PRIYA_SHARMA"])

    assert result["candidate_count"] == 2
    assert len(result["candidates"]) == 2
    assert "python" in result["common_skills"]
    assert result["experience_difference"] == 2


def test_compare_three_candidates():
    result = compare_candidates([
        "ARUN_KUMAR",
        "PRIYA_SHARMA",
        "KARTHIK_RAJ",
    ])

    assert result["candidate_count"] == 3
    assert "sql" in result["common_skills"]


def test_compare_requires_two_candidates():
    with pytest.raises(ValueError):
        compare_candidates(["ARUN_KUMAR"])


def test_compare_rejects_unknown_candidate():
    with pytest.raises(ValueError):
        compare_candidates(["ARUN_KUMAR", "UNKNOWN"])


def test_generate_interview_questions():
    questions = generate_interview_questions("ARUN_KUMAR")

    assert len(questions) >= 5
    assert any("Python" in question for question in questions)
    assert any("Django" in question for question in questions)


def test_unknown_candidate_interview_questions():
    with pytest.raises(ValueError):
        generate_interview_questions("UNKNOWN")


def test_extract_requirements_tool():
    requirements = extract_requirements_tool(
        "Job Title: Python Developer\n"
        "3+ years of experience with Python and Django."
    )

    assert requirements.job_title == "Python Developer"
    assert "python" in requirements.must_have_skills
