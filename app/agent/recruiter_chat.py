import re
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from app.models.candidate import JobRequirements
from app.retrieval.resume_ingestion import load_candidates
from app.tools.requirement_extractor import extract_requirements
from app.tools.recruitment_tools import (
    compare_candidates,
    generate_interview_questions,
)
from app.evaluation.candidate_scorer import rank_candidates


class RecruiterChatState(TypedDict, total=False):
    query: str
    job_description: str
    requirements: JobRequirements
    candidates: list
    shortlist: list
    response: str
    action: str


def resolve_candidate_ids(query: str, candidates: list) -> list[str]:
    """Resolve candidate names or IDs mentioned in a query."""

    query_lower = query.lower()
    found = []

    for candidate in candidates:
        if (
            candidate.candidate_id.lower() in query_lower
            or candidate.name.lower() in query_lower
        ):
            found.append(candidate.candidate_id)

    return found


def process_recruiter_query(state: RecruiterChatState) -> dict[str, Any]:
    query = state.get("query", "").strip()

    if not query:
        return {
            "action": "invalid",
            "response": "Please enter a recruiter query.",
        }

    candidates = state.get("candidates") or load_candidates()

    requirements = state.get("requirements")

    if requirements is None and state.get("job_description"):
        requirements = extract_requirements(state["job_description"])

    query_lower = query.lower()

    # Interview question generation
    if "interview" in query_lower and (
        "question" in query_lower or "generate" in query_lower
    ):
        candidate_ids = resolve_candidate_ids(query, candidates)

        if len(candidate_ids) != 1:
            return {
                "action": "interview_questions",
                "response": (
                    "Please specify exactly one candidate by name or ID."
                ),
            }

        questions = generate_interview_questions(candidate_ids[0])

        return {
            "action": "interview_questions",
            "response": (
                f"INTERVIEW QUESTIONS: {candidate_ids[0]}\n\n"
                + "\n".join(
                    f"{index}. {question}"
                    for index, question in enumerate(questions, 1)
                )
            ),
        }

    # Candidate comparison
    if "compare" in query_lower or "why" in query_lower:
        candidate_ids = resolve_candidate_ids(query, candidates)

        top_match = re.search(r"top\s+(\d+)", query_lower)

        if top_match:
            count = min(int(top_match.group(1)), len(candidates))

            if requirements is not None:
                ranked = rank_candidates(candidates, requirements)
                candidate_ids = [
                    match.candidate_id for match in ranked[:count]
                ]
            else:
                return {
                    "action": "comparison",
                    "response": (
                        "Please provide a job description first so I can "
                        "rank candidates and identify the top candidates."
                    ),
                }

        if len(candidate_ids) < 2:
            return {
                "action": "comparison",
                "response": (
                    "Please specify at least two candidates, or ask me "
                    "to compare the top candidates."
                ),
            }

        result = compare_candidates(candidate_ids, requirements)

        lines = [
            "CANDIDATE COMPARISON",
            "=" * 40,
        ]

        if result["job_title"]:
            lines.append(f"Job: {result['job_title']}")

        for item in result["candidates"]:
            lines.extend([
                "",
                f"Candidate: {item['name']} ({item['candidate_id']})",
                f"Experience: {item['experience_years']} years",
            ])

            match = item.get("job_match")

            if match:
                lines.extend([
                    f"Ranking: #{match['ranking']}",
                    f"Overall score: {match['overall_score']}/100",
                    f"Must-have score: {match['must_have_score']}/100",
                    f"Preferred score: {match['nice_to_have_score']}/100",
                    f"Experience score: {match['experience_score']}/100",
                    f"Matched skills: {', '.join(match['matched_skills']) or 'None'}",
                    f"Missing mandatory skills: {', '.join(match['missing_skills']) or 'None'}",
                    f"Gaps: {'; '.join(match['gaps']) or 'None'}",
                ])

        if requirements:
            lines.extend([
                "",
                "Ranking is based on the configured weighted scoring model.",
                "This is a screening aid, not a final hiring decision.",
            ])

        return {
            "action": "comparison",
            "response": "\n".join(lines),
        }

    return {
        "action": "unknown",
        "response": (
            "I can compare candidates, explain their rankings, "
            "or generate candidate-specific interview questions."
        ),
    }


def build_recruiter_chat_graph():
    workflow = StateGraph(RecruiterChatState)

    workflow.add_node("process_query", process_recruiter_query)

    workflow.add_edge(START, "process_query")
    workflow.add_edge("process_query", END)

    return workflow.compile()


recruiter_chat_agent = build_recruiter_chat_graph()
