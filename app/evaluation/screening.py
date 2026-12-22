import re
from typing import Any

from app.models.candidate import CandidateProfile, JobRequirements
from app.evaluation.candidate_scorer import rank_candidates


def extract_resume_evidence(
    candidate: CandidateProfile,
    skills: list[str],
) -> dict[str, str]:
    """Find resume text supporting extracted candidate skills."""

    evidence = {}
    text = candidate.resume_text or ""

    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)

    for skill in skills:
        matching = [
            sentence.strip()
            for sentence in sentences
            if re.search(re.escape(skill), sentence, re.IGNORECASE)
        ]

        evidence[skill] = (
            matching[0][:300]
            if matching
            else "Skill found in extracted profile; verify original resume."
        )

    return evidence


def suggest_improvements(match) -> list[str]:
    """Generate job-related improvement suggestions for borderline candidates."""

    suggestions = []

    for skill in match.missing_skills:
        suggestions.append(
            f"Demonstrate practical experience with mandatory skill: {skill}."
        )

    experience_gap = next(
        (gap for gap in match.gaps if gap.startswith("Experience gap:")),
        None,
    )

    if experience_gap:
        suggestions.append(
            "Provide evidence of relevant project responsibilities and "
            "actual professional experience to clarify the experience gap."
        )

    if match.nice_to_have_score < 100:
        suggestions.append(
            "Provide project examples or certifications demonstrating "
            "the preferred skills listed in the job description."
        )

    if not suggestions:
        suggestions.append(
            "Prepare measurable examples of technical contributions, "
            "problem-solving and project outcomes for the interview."
        )

    return suggestions


def analyze_candidate(
    candidate: CandidateProfile,
    match,
) -> dict[str, Any]:
    """Perform a deeper, evidence-oriented screening analysis."""

    if (
        match.overall_score >= 75
        and not match.missing_skills
        and match.experience_score >= 100
    ):
        recommendation = "ADVANCE_TO_INTERVIEW"
    elif match.overall_score >= 55:
        recommendation = "BORDERLINE_REVIEW"
    else:
        recommendation = "DO_NOT_PRIORITIZE"

    evidence = extract_resume_evidence(
        candidate,
        match.matched_skills,
    )

    return {
        "candidate_id": candidate.candidate_id,
        "candidate_name": candidate.name,
        "ranking": match.ranking,
        "overall_score": match.overall_score,
        "recommendation": recommendation,
        "experience_years": candidate.experience_years,
        "matched_skills": match.matched_skills,
        "missing_mandatory_skills": match.missing_skills,
        "strengths": match.strengths,
        "gaps": match.gaps,
        "resume_evidence": evidence,
        "improvement_suggestions": (
            suggest_improvements(match)
            if recommendation == "BORDERLINE_REVIEW"
            else []
        ),
        "human_review_required": True,
    }


def screen_candidates(
    candidates: list[CandidateProfile],
    requirements: JobRequirements,
    top_n: int = 10,
) -> dict[str, Any]:
    """
    Multi-round screening:
    Round 1: Score and rank all available candidates.
    Round 2: Select the top N.
    Round 3: Perform deeper analysis of shortlisted candidates.
    """

    if top_n < 1:
        raise ValueError("top_n must be at least 1.")

    if not candidates:
        return {
            "total_candidates": 0,
            "requested_shortlist_size": top_n,
            "shortlisted_count": 0,
            "round_1": [],
            "round_2": [],
            "round_3": [],
            "final_recommendation": (
                "No candidates available for screening."
            ),
            "human_decision_required": True,
        }

    ranked = rank_candidates(candidates, requirements)
    candidate_lookup = {
        candidate.candidate_id: candidate
        for candidate in candidates
    }

    shortlist = ranked[:top_n]

    detailed_analysis = [
        analyze_candidate(
            candidate_lookup[match.candidate_id],
            match,
        )
        for match in shortlist
    ]

    advance_count = sum(
        item["recommendation"] == "ADVANCE_TO_INTERVIEW"
        for item in detailed_analysis
    )

    borderline_count = sum(
        item["recommendation"] == "BORDERLINE_REVIEW"
        for item in detailed_analysis
    )

    do_not_prioritize_count = sum(
        item["recommendation"] == "DO_NOT_PRIORITIZE"
        for item in detailed_analysis
    )

    return {
        "total_candidates": len(candidates),
        "requested_shortlist_size": top_n,
        "shortlisted_count": len(shortlist),

        "round_1": [
            {
                "candidate_id": match.candidate_id,
                "candidate_name": match.candidate_name,
                "score": match.overall_score,
                "ranking": match.ranking,
            }
            for match in ranked
        ],

        "round_2": [
            {
                "candidate_id": match.candidate_id,
                "candidate_name": match.candidate_name,
                "score": match.overall_score,
                "ranking": match.ranking,
                "matched_skills": match.matched_skills,
                "missing_skills": match.missing_skills,
            }
            for match in shortlist
        ],

        "round_3": detailed_analysis,

        "summary": {
            "advance_to_interview": advance_count,
            "borderline_review": borderline_count,
            "do_not_prioritize": do_not_prioritize_count,
        },

        "final_recommendation": (
            "The screening results provide provisional interview "
            "prioritization only. They do not establish whether a "
            "candidate should be hired. Conduct interviews and "
            "human review before making a hiring decision."
        ),

        "human_decision_required": True,
    }
