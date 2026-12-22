from app.models.candidate import CandidateProfile, JobRequirements
from app.retrieval.resume_ingestion import load_candidates
from app.tools.requirement_extractor import extract_requirements
from app.evaluation.candidate_scorer import (
    calculate_candidate_match,
    rank_candidates,
)


def get_candidate(candidate_id: str) -> CandidateProfile:
    """Find a candidate using their ID."""
    candidates = load_candidates()

    for candidate in candidates:
        if candidate.candidate_id.lower() == candidate_id.lower():
            return candidate

    raise ValueError(f"Candidate not found: {candidate_id}")


def compare_candidates(
    candidate_ids: list[str],
    requirements: JobRequirements | None = None,
) -> dict:
    """Compare candidates, optionally against a specific job."""

    if len(candidate_ids) < 2:
        raise ValueError("Select at least two candidates to compare.")

    normalized_ids = [candidate_id.strip().lower() for candidate_id in candidate_ids]

    if any(not candidate_id for candidate_id in normalized_ids):
        raise ValueError("Candidate IDs cannot be empty.")

    if len(set(normalized_ids)) != len(normalized_ids):
        raise ValueError("Duplicate candidate IDs are not allowed.")

    candidates = [get_candidate(candidate_id) for candidate_id in candidate_ids]

    skill_sets = [
        {skill.lower() for skill in candidate.skills}
        for candidate in candidates
    ]

    common_skills = set.intersection(*skill_sets)
    all_skills = set.union(*skill_sets)

    comparison = []

    for candidate in candidates:
        candidate_skills = {skill.lower() for skill in candidate.skills}

        item = {
            "candidate_id": candidate.candidate_id,
            "name": candidate.name,
            "experience_years": candidate.experience_years,
            "skills": sorted(candidate_skills),
            "education": candidate.education,
            "email": candidate.email,
            "strengths": [
                f"Has {skill}" for skill in sorted(candidate_skills)
            ],
        }

        if requirements is not None:
            match = calculate_candidate_match(candidate, requirements)

            item["job_match"] = {
                "overall_score": match.overall_score,
                "must_have_score": match.must_have_score,
                "nice_to_have_score": match.nice_to_have_score,
                "experience_score": match.experience_score,
                "matched_skills": match.matched_skills,
                "missing_skills": match.missing_skills,
                "strengths": match.strengths,
                "gaps": match.gaps,
            }

        comparison.append(item)

    if requirements is not None:
        ranked = rank_candidates(candidates, requirements)
        ranking = {
            match.candidate_id: match.ranking
            for match in ranked
        }

        for item in comparison:
            item["job_match"]["ranking"] = ranking[item["candidate_id"]]

        comparison.sort(
            key=lambda item: item["job_match"]["ranking"]
        )

    return {
        "candidate_count": len(candidates),
        "common_skills": sorted(common_skills),
        "combined_skill_set": sorted(all_skills),
        "experience_difference": round(
            max(c.experience_years for c in candidates)
            - min(c.experience_years for c in candidates),
            2,
        ),
        "job_title": requirements.job_title if requirements else None,
        "candidates": comparison,
    }


def generate_interview_questions(candidate_id: str) -> list[str]:
    """Generate technical interview questions from resume evidence."""

    candidate = get_candidate(candidate_id)

    questions = [
        "Can you walk us through one backend project you worked on and explain your individual contribution?",
        "How do you approach debugging and resolving a production issue?",
        "How do you test your code before releasing it?",
    ]

    skill_questions = {
        "python": "Explain Python decorators, generators and where you have used them.",
        "django": "Explain Django's request-response lifecycle and how you structure a Django REST API.",
        "fastapi": "How does FastAPI handle request validation and dependency injection?",
        "flask": "How do you manage routes, configuration and error handling in Flask?",
        "sql": "Explain how you would investigate and optimize a slow SQL query.",
        "postgresql": "How do you use indexes and transactions in PostgreSQL?",
        "mysql": "How would you analyze and improve a slow MySQL query?",
        "mongodb": "When would you choose MongoDB over a relational database?",
        "redis": "Describe a caching use case for Redis and how you would handle cache invalidation.",
        "docker": "Explain how you would package and deploy a backend service using Docker.",
        "aws": "Which AWS services have you used, and how did they support your application?",
        "react": "How do you manage API integration and component state in React?",
        "javascript": "Explain asynchronous JavaScript and how you handle API failures.",
        "pandas": "How have you used Pandas to clean or transform data?",
        "numpy": "Explain how NumPy arrays differ from standard Python lists.",
    }

    for skill in candidate.skills:
        question = skill_questions.get(skill.lower())
        if question and question not in questions:
            questions.append(question)

    questions.append(
        "What technical improvement would you make to a project you described in your resume?"
    )

    return questions


def extract_requirements_tool(jd: str) -> JobRequirements:
    """Expose job requirement extraction as a recruitment tool."""
    return extract_requirements(jd)
