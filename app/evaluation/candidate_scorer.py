
from app.models.candidate import (
    CandidateProfile,
    JobRequirements,
    CandidateMatch,
)


def normalize_skills(skills: list[str]) -> set[str]:
    return {
        skill.strip().lower()
        for skill in skills
        if skill.strip()
    }


def calculate_candidate_match(
    candidate: CandidateProfile,
    requirements: JobRequirements,
) -> CandidateMatch:

    candidate_skills = normalize_skills(candidate.skills)

    must_have = normalize_skills(
        requirements.must_have_skills
    )

    nice_to_have = normalize_skills(
        requirements.nice_to_have_skills
    )

    matched_must = candidate_skills & must_have
    matched_nice = candidate_skills & nice_to_have

    missing_skills = must_have - candidate_skills

    must_score = (
        len(matched_must) / len(must_have) * 100
        if must_have else 100.0
    )

    nice_score = (
        len(matched_nice) / len(nice_to_have) * 100
        if nice_to_have else 100.0
    )

    minimum_experience = requirements.minimum_experience

    if minimum_experience <= 0:
        experience_score = 100.0
    else:
        experience_score = min(
            candidate.experience_years / minimum_experience,
            1.0
        ) * 100

    overall_score = (
        must_score * 0.50
        + nice_score * 0.15
        + experience_score * 0.35
    )

    strengths = [
        f"Matched must-have skill: {skill}"
        for skill in sorted(matched_must)
    ]

    strengths.extend([
        f"Matched preferred skill: {skill}"
        for skill in sorted(matched_nice)
    ])

    if minimum_experience > 0:
        if candidate.experience_years >= minimum_experience:
            strengths.append(
                f"Meets experience requirement: "
                f"{candidate.experience_years} years"
            )
        else:
            strengths.append(
                f"Experience: {candidate.experience_years} years"
            )

    gaps = [
        f"Missing must-have skill: {skill}"
        for skill in sorted(missing_skills)
    ]

    if candidate.experience_years < minimum_experience:
        gaps.append(
            f"Experience gap: requires {minimum_experience} years, "
            f"candidate has {candidate.experience_years}"
        )

    return CandidateMatch(
        candidate_id=candidate.candidate_id,
        candidate_name=candidate.name,
        overall_score=round(overall_score, 2),
        must_have_score=round(must_score, 2),
        nice_to_have_score=round(nice_score, 2),
        experience_score=round(experience_score, 2),
        matched_skills=sorted(matched_must | matched_nice),
        missing_skills=sorted(missing_skills),
        strengths=strengths,
        gaps=gaps,
    )


def rank_candidates(
    candidates: list[CandidateProfile],
    requirements: JobRequirements,
) -> list[CandidateMatch]:

    matches = [
        calculate_candidate_match(candidate, requirements)
        for candidate in candidates
    ]

    matches.sort(
        key=lambda item: (
            -item.overall_score,
            item.candidate_id
        )
    )

    for index, match in enumerate(matches, start=1):
        match.ranking = index

    return matches
