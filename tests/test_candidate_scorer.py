
import pytest

from app.models.candidate import (
    CandidateProfile,
    JobRequirements,
)

from app.evaluation.candidate_scorer import (
    calculate_candidate_match,
    rank_candidates,
)


@pytest.fixture
def requirements():
    return JobRequirements(
        job_title="Python Backend Developer",
        must_have_skills=[
            "python",
            "django",
            "sql",
        ],
        nice_to_have_skills=[
            "docker",
            "aws",
        ],
        minimum_experience=3,
    )


def test_perfect_candidate_match(requirements):
    candidate = CandidateProfile(
        candidate_id="C001",
        name="John",
        skills=[
            "Python",
            "Django",
            "SQL",
            "Docker",
            "AWS",
        ],
        experience_years=5,
    )

    result = calculate_candidate_match(
        candidate,
        requirements
    )

    assert result.must_have_score == 100
    assert result.nice_to_have_score == 100
    assert result.experience_score == 100
    assert result.overall_score == 100


def test_missing_mandatory_skill(requirements):
    candidate = CandidateProfile(
        candidate_id="C002",
        name="Jane",
        skills=["Python", "SQL"],
        experience_years=4,
    )

    result = calculate_candidate_match(
        candidate,
        requirements
    )

    assert "django" in result.missing_skills
    assert result.must_have_score < 100


def test_experience_scoring(requirements):
    candidate = CandidateProfile(
        candidate_id="C003",
        name="Candidate C",
        skills=["Python", "Django", "SQL"],
        experience_years=1.5,
    )

    result = calculate_candidate_match(
        candidate,
        requirements
    )

    assert result.experience_score == 50
    assert result.overall_score < 100


def test_candidate_ranking(requirements):
    candidates = [
        CandidateProfile(
            candidate_id="C002",
            name="Candidate B",
            skills=["Python", "SQL"],
            experience_years=3,
        ),
        CandidateProfile(
            candidate_id="C001",
            name="Candidate A",
            skills=["Python", "Django", "SQL", "AWS"],
            experience_years=5,
        ),
    ]

    results = rank_candidates(
        candidates,
        requirements
    )

    assert results[0].candidate_id == "C001"
    assert results[0].ranking == 1
    assert results[1].ranking == 2


def test_empty_candidate_list(requirements):
    results = rank_candidates([], requirements)

    assert results == []
