from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from app.models.candidate import CandidateProfile, JobRequirements, CandidateMatch
from app.retrieval.resume_ingestion import load_candidates
from app.tools.requirement_extractor import extract_requirements
from app.evaluation.candidate_scorer import rank_candidates as score_candidates


class RecruitmentState(TypedDict, total=False):
    job_description: str
    updated_job_description: str
    requirements: JobRequirements
    candidates: list[CandidateProfile]
    shortlist: list[CandidateMatch]
    conversation_history: list[dict[str, str]]
    feedback: str
    report: str
    iteration: int
    status: str


def parse_job_description(state: RecruitmentState) -> dict[str, Any]:
    jd = state.get("updated_job_description") or state.get("job_description", "")

    if not jd.strip():
        raise ValueError("A job description is required.")

    history = list(state.get("conversation_history", []))
    history.append({
        "role": "user",
        "content": jd,
    })

    return {
        "job_description": jd,
        "updated_job_description": "",
        "conversation_history": history,
        "status": "Job description received",
    }


def extract_job_requirements(state: RecruitmentState) -> dict[str, Any]:
    requirements = extract_requirements(
        state["job_description"]
    )

    return {
        "requirements": requirements,
        "status": "Job requirements extracted",
    }


def search_resumes(state: RecruitmentState) -> dict[str, Any]:
    candidates = load_candidates()

    return {
        "candidates": candidates,
        "status": f"Loaded {len(candidates)} candidate resumes",
    }


def rank_candidate_profiles(state: RecruitmentState) -> dict[str, Any]:
    matches = score_candidates(
        state.get("candidates", []),
        state["requirements"],
    )

    return {
        "shortlist": matches,
        "status": f"Ranked {len(matches)} candidates",
    }


def generate_shortlist_report(state: RecruitmentState) -> dict[str, Any]:
    requirements = state["requirements"]
    matches = state.get("shortlist", [])

    lines = [
        f"RECRUITMENT SHORTLIST: {requirements.job_title}",
        "=" * 55,
        f"Minimum experience: {requirements.minimum_experience} years",
        f"Must-have skills: {', '.join(requirements.must_have_skills) or 'Not specified'}",
        f"Preferred skills: {', '.join(requirements.nice_to_have_skills) or 'Not specified'}",
        "",
        "CANDIDATE RANKING",
        "-" * 55,
    ]

    if not matches:
        lines.append("No candidates were found.")

    for match in matches:
        lines.extend([
            f"{match.ranking}. {match.candidate_name} ({match.candidate_id})",
            f"   Overall score: {match.overall_score:.2f}/100",
            f"   Must-have score: {match.must_have_score:.2f}/100",
            f"   Preferred score: {match.nice_to_have_score:.2f}/100",
            f"   Experience score: {match.experience_score:.2f}/100",
            f"   Matched skills: {', '.join(match.matched_skills) or 'None'}",
            f"   Missing mandatory skills: {', '.join(match.missing_skills) or 'None'}",
            f"   Strengths: {'; '.join(match.strengths) or 'None identified'}",
            f"   Gaps: {'; '.join(match.gaps) or 'None identified'}",
            "",
        ])

    lines.extend([
        "IMPORTANT",
        "Scores are transparent baseline matching indicators, not validated hiring assessments.",
        "Missing mandatory skills must be reviewed separately.",
        "The recruiter retains the final screening and hiring decision.",
    ])

    report = "\n".join(lines)

    history = list(state.get("conversation_history", []))
    history.append({
        "role": "assistant",
        "content": report,
    })

    return {
        "report": report,
        "conversation_history": history,
        "iteration": state.get("iteration", 0) + 1,
        "status": "Shortlist report generated",
    }


def process_human_feedback(state: RecruitmentState) -> dict[str, Any]:
    updated_jd = state.get("updated_job_description", "").strip()
    feedback = state.get("feedback", "").strip()

    if updated_jd:
        new_jd = updated_jd
        feedback_text = "Recruiter supplied updated job requirements."
    elif feedback:
        replacement_phrases = (
            "updated role:",
            "updated job description:",
            "updated requirements:",
            "replace requirements:",
            "new requirements:",
        )

        is_replacement = feedback.lower().lstrip().startswith(
            replacement_phrases
        )

        if is_replacement:
            new_jd = feedback
        else:
            new_jd = (
                state["job_description"]
                + "\n\nRecruiter feedback / additional requirements:\n"
                + feedback
            )

        feedback_text = feedback
    else:
        return {"status": "No recruiter feedback supplied"}

    history = list(state.get("conversation_history", []))
    history.append({
        "role": "user",
        "content": feedback_text,
    })

    return {
        "job_description": new_jd,
        "updated_job_description": "",
        "feedback": "",
        "conversation_history": history,
        "status": "Recruiter feedback applied",
    }


def route_after_report(state: RecruitmentState) -> str:
    has_feedback = bool(
        state.get("feedback", "").strip()
        or state.get("updated_job_description", "").strip()
    )

    if has_feedback and state.get("iteration", 0) < 3:
        return "human_feedback"

    return "end"


def build_recruitment_graph():
    workflow = StateGraph(RecruitmentState)

    workflow.add_node("parse_job_description", parse_job_description)
    workflow.add_node("extract_requirements", extract_job_requirements)
    workflow.add_node("search_resumes", search_resumes)
    workflow.add_node("rank_candidates", rank_candidate_profiles)
    workflow.add_node("generate_report", generate_shortlist_report)
    workflow.add_node("human_feedback", process_human_feedback)

    workflow.add_edge(START, "parse_job_description")
    workflow.add_edge("parse_job_description", "extract_requirements")
    workflow.add_edge("extract_requirements", "search_resumes")
    workflow.add_edge("search_resumes", "rank_candidates")
    workflow.add_edge("rank_candidates", "generate_report")

    workflow.add_conditional_edges(
        "generate_report",
        route_after_report,
        {
            "human_feedback": "human_feedback",
            "end": END,
        },
    )

    workflow.add_edge("human_feedback", "extract_requirements")

    return workflow.compile()


recruitment_agent = build_recruitment_graph()
