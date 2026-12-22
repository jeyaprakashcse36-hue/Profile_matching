from pathlib import Path

from app.models.candidate import JobRequirements, CandidateMatch
from app.retrieval.resume_ingestion import load_candidates
from app.tools.requirement_extractor import extract_requirements
from app.evaluation.candidate_scorer import rank_candidates


def search_and_rank_candidates(
    job_description: str,
    resume_directory: str | Path = "data/sample_resumes",
) -> dict:
    """
    Extract job requirements, load available resumes,
    and rank candidates against the requirements.
    """

    requirements: JobRequirements = extract_requirements(
        job_description
    )

    candidates = load_candidates(resume_directory)

    matches: list[CandidateMatch] = rank_candidates(
        candidates,
        requirements,
    )

    return {
        "requirements": requirements,
        "candidate_count": len(candidates),
        "matches": matches,
    }
