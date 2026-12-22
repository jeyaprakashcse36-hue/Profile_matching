import pytest

from app.evaluation.screening import (
    screen_candidates,
    analyze_candidate,
)
from app.retrieval.resume_ingestion import load_candidates
from app.tools.requirement_extractor import extract_requirements
from app.evaluation.candidate_scorer import rank_candidates


JOB_DESCRIPTION = """
Job Title: Python Backend Developer
Requirements:
- 3+ years of experience
- Python, Django, SQL
- Nice to have: AWS, Docker
"""


def test_screening_returns_top_candidates():
    candidates = load_candidates()
    requirements = extract_requirements(JOB_DESCRIPTION)

    result = screen_candidates(candidates, requirements, top_n=2)

    assert result["total_candidates"] == 3
    assert result["shortlisted_count"] == 2
    assert len(result["round_1"]) == 3
    assert len(result["round_2"]) == 2
    assert len(result["round_3"]) == 2


def test_screening_handles_fewer_than_ten_candidates():
    candidates = load_candidates()
    requirements = extract_requirements(JOB_DESCRIPTION)

    result = screen_candidates(candidates, requirements, top_n=10)

    assert result["total_candidates"] == 3
    assert result["requested_shortlist_size"] == 10
    assert result["shortlisted_count"] == 3


def test_screening_round_one_is_ranked():
    candidates = load_candidates()
    requirements = extract_requirements(JOB_DESCRIPTION)

    result = screen_candidates(candidates, requirements)

    scores = [
        item["score"] for item in result["round_1"]
    ]

    assert scores == sorted(scores, reverse=True)


def test_deep_analysis_contains_evidence_and_gaps():
    candidates = load_candidates()
    requirements = extract_requirements(JOB_DESCRIPTION)

    ranked = rank_candidates(candidates, requirements)
    candidate = next(
        item for item in candidates
        if item.candidate_id == ranked[0].candidate_id
    )

    analysis = analyze_candidate(candidate, ranked[0])

    assert analysis["candidate_id"] == candidate.candidate_id
    assert "strengths" in analysis
    assert "gaps" in analysis
    assert "resume_evidence" in analysis
    assert analysis["human_review_required"] is True


def test_borderline_candidates_receive_improvement_suggestions():
    candidates = load_candidates()
    requirements = extract_requirements(JOB_DESCRIPTION)

    result = screen_candidates(candidates, requirements)

    borderline = [
        item for item in result["round_3"]
        if item["recommendation"] == "BORDERLINE_REVIEW"
    ]

    for candidate in borderline:
        assert len(candidate["improvement_suggestions"]) > 0


def test_screening_requires_human_decision():
    candidates = load_candidates()
    requirements = extract_requirements(JOB_DESCRIPTION)

    result = screen_candidates(candidates, requirements)

    assert result["human_decision_required"] is True
    assert "do not establish" in result["final_recommendation"]


def test_screening_rejects_invalid_shortlist_size():
    candidates = load_candidates()
    requirements = extract_requirements(JOB_DESCRIPTION)

    with pytest.raises(ValueError):
        screen_candidates(candidates, requirements, top_n=0)


def test_empty_candidate_screening():
    requirements = extract_requirements(JOB_DESCRIPTION)

    result = screen_candidates([], requirements)

    assert result["total_candidates"] == 0
    assert result["shortlisted_count"] == 0
