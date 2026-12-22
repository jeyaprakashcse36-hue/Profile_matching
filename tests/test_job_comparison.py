from app.tools.recruitment_tools import compare_candidates
from app.tools.requirement_extractor import extract_requirements


def test_job_specific_comparison_returns_scores():
    requirements = extract_requirements(
        "Job Title: Python Backend Developer\n"
        "3+ years of experience\n"
        "Python, Django, SQL\n"
        "Nice to have: AWS, Docker"
    )

    result = compare_candidates(
        ["ARUN_KUMAR", "PRIYA_SHARMA"],
        requirements,
    )

    assert result["candidate_count"] == 2
    assert result["job_title"] == "Python Backend Developer"
    assert len(result["candidates"]) == 2

    for candidate in result["candidates"]:
        assert "job_match" in candidate
        assert 0 <= candidate["job_match"]["overall_score"] <= 100
        assert "missing_skills" in candidate["job_match"]
        assert "gaps" in candidate["job_match"]


def test_job_comparison_is_ranked_by_job_match():
    requirements = extract_requirements(
        "Job Title: Python Backend Developer\n"
        "3+ years of experience\n"
        "Python, Django, SQL\n"
        "Nice to have: AWS, Docker"
    )

    result = compare_candidates(
        ["PRIYA_SHARMA", "ARUN_KUMAR"],
        requirements,
    )

    first = result["candidates"][0]
    second = result["candidates"][1]

    assert first["job_match"]["ranking"] == 1
    assert second["job_match"]["ranking"] == 2
    assert (
        first["job_match"]["overall_score"]
        >= second["job_match"]["overall_score"]
    )


def test_comparison_without_requirements_remains_supported():
    result = compare_candidates(["ARUN_KUMAR", "PRIYA_SHARMA"])

    assert result["candidate_count"] == 2
    assert result["job_title"] is None
    assert "job_match" not in result["candidates"][0]
