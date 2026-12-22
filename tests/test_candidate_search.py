from app.tools.candidate_search import search_and_rank_candidates


SAMPLE_DIR = "data/sample_resumes"

JOB_DESCRIPTION = """
Job Title: Python Backend Developer

Requirements:
- 3+ years of experience
- Python, Django, SQL
- Nice to have: AWS, Docker
"""


def test_search_and_rank_returns_all_candidates():
    result = search_and_rank_candidates(
        JOB_DESCRIPTION,
        SAMPLE_DIR,
    )

    assert result["candidate_count"] == 3
    assert len(result["matches"]) == 3


def test_candidates_are_ranked_correctly():
    result = search_and_rank_candidates(
        JOB_DESCRIPTION,
        SAMPLE_DIR,
    )

    matches = result["matches"]

    assert matches[0].candidate_name == "Arun Kumar"
    assert matches[0].ranking == 1


def test_candidate_ranking_is_descending():
    result = search_and_rank_candidates(
        JOB_DESCRIPTION,
        SAMPLE_DIR,
    )

    scores = [
        match.overall_score
        for match in result["matches"]
    ]

    assert scores == sorted(scores, reverse=True)


def test_missing_mandatory_skills_are_reported():
    result = search_and_rank_candidates(
        JOB_DESCRIPTION,
        SAMPLE_DIR,
    )

    karthik = next(
        match
        for match in result["matches"]
        if match.candidate_name == "Karthik Raj"
    )

    assert "django" in karthik.missing_skills


def test_empty_resume_directory(tmp_path):
    result = search_and_rank_candidates(
        JOB_DESCRIPTION,
        tmp_path,
    )

    assert result["candidate_count"] == 0
    assert result["matches"] == []
