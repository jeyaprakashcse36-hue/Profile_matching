
from pathlib import Path

import pandas as pd
import streamlit as st

from app.agent.recruiter_chat import recruiter_chat_agent
from app.evaluation.screening import screen_candidates
from app.retrieval.resume_ingestion import load_candidates
from app.tools.requirement_extractor import extract_requirements


PROJECT_ROOT = Path(__file__).resolve().parents[2]
RESUME_DIRECTORY = PROJECT_ROOT / "data" / "sample_resumes"


st.set_page_config(
    page_title="Recruitment Matching Agent",
    page_icon="",
    layout="wide",
)

st.title(" Recruitment Matching Agent")
st.caption(
    "AI-assisted candidate screening, comparison and interview preparation"
)


@st.cache_data
def get_candidates():
    return load_candidates(str(RESUME_DIRECTORY))


candidates = get_candidates()

if "screening_result" not in st.session_state:
    st.session_state.screening_result = None

if "job_description" not in st.session_state:
    st.session_state.job_description = ""

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


st.sidebar.header("Recruitment Overview")
st.sidebar.metric("Available candidates", len(candidates))
st.sidebar.caption("Human recruiter retains the final hiring decision.")


tab_screening, tab_chat, tab_candidates = st.tabs(
    ["Candidate Screening", "Recruiter Assistant", "Resume Database"]
)


with tab_screening:
    st.subheader("Job Description")

    job_description = st.text_area(
        "Enter the job description and requirements",
        value=st.session_state.job_description,
        height=220,
        placeholder=(
            "Job Title: Python Backend Developer\n"
            "Requirements:\n"
            "- 3+ years of experience\n"
            "- Python, Django, SQL\n"
            "- Nice to have: AWS, Docker"
        ),
    )

    col1, col2 = st.columns([1, 1])

    with col1:
        top_n = st.number_input(
            "Shortlist size",
            min_value=1,
            max_value=max(1, len(candidates)),
            value=min(10, len(candidates)),
        )

    with col2:
        st.write("")
        st.write("")
        run_screening = st.button(
            "Run Candidate Screening",
            type="primary",
            width='stretch',
        )

    if run_screening:
        if not job_description.strip():
            st.warning("Please enter a job description.")
        else:
            try:
                requirements = extract_requirements(job_description)

                result = screen_candidates(
                    candidates=candidates,
                    requirements=requirements,
                    top_n=int(top_n),
                )

                st.session_state.job_description = job_description
                st.session_state.screening_result = result
                st.success("Candidate screening completed.")

            except Exception as exc:
                st.error(f"Screening failed: {exc}")

    result = st.session_state.screening_result

    if result:
        st.divider()
        st.subheader("Screening Summary")

        col1, col2, col3 = st.columns(3)

        col1.metric("Total candidates", result["total_candidates"])
        col2.metric("Shortlisted", result["shortlisted_count"])
        col3.metric(
            "Advance to interview",
            result["summary"]["advance_to_interview"],
        )

        summary = result["summary"]

        st.write(
            f"**Borderline review:** {summary['borderline_review']}  "
            f" | **Do not prioritize:** "
            f"{summary['do_not_prioritize']}"
        )

        st.subheader("Round 1 - Candidate Ranking")

        st.dataframe(
            pd.DataFrame(result["round_1"]),
            width='stretch',
            hide_index=True,
        )

        st.subheader("Round 2 - Shortlisted Candidates")

        st.dataframe(
            pd.DataFrame(result["round_2"]),
            width='stretch',
            hide_index=True,
        )

        st.subheader("Round 3 - Deep Candidate Analysis")

        for candidate in result["round_3"]:
            with st.expander(
                f"#{candidate['ranking']} "
                f"{candidate['candidate_name']} - "
                f"{candidate['overall_score']}%"
            ):
                st.write(
                    "**Screening recommendation:**",
                    candidate["recommendation"],
                )

                st.write(
                    "**Experience:**",
                    f"{candidate['experience_years']} years",
                )

                st.write("**Matched skills:**")
                st.write(", ".join(candidate["matched_skills"]) or "None")

                st.write("**Missing mandatory skills:**")
                st.write(
                    ", ".join(candidate["missing_mandatory_skills"])
                    or "None"
                )

                st.write("**Strengths:**")
                for item in candidate["strengths"]:
                    st.write(f"- {item}")

                st.write("**Gaps:**")
                for item in candidate["gaps"]:
                    st.write(f"- {item}")

                st.write("**Resume evidence:**")
                st.json(candidate["resume_evidence"])

                if candidate["improvement_suggestions"]:
                    st.write("**Improvement suggestions:**")
                    for suggestion in candidate["improvement_suggestions"]:
                        st.write(f"- {suggestion}")

        st.info(result["final_recommendation"])


with tab_chat:
    st.subheader("Recruiter Assistant")
    st.write(
        "Ask questions about candidate rankings, comparisons and "
        "interview preparation."
    )

    if not st.session_state.job_description:
        st.warning(
            "Run candidate screening first to establish the job "
            "requirements for ranking and comparison questions."
        )

    query = st.text_input(
        "Your question",
        placeholder=(
            "Compare Arun and Priya\n"
            "Why is Arun ranked higher?\n"
            "Generate interview questions for Arun"
        ),
    )

    if st.button("Ask Recruiter Assistant", type="primary"):
        if not query.strip():
            st.warning("Enter a question first.")
        else:
            try:
                response = recruiter_chat_agent.invoke(
                    {
                        "query": query,
                        "job_description": st.session_state.job_description,
                        "candidates": candidates,
                    }
                )

                answer = response.get(
                    "response",
                    "No response was generated.",
                )

                st.session_state.chat_history.append(
                    {"question": query, "answer": answer}
                )

            except Exception as exc:
                st.error(f"Assistant error: {exc}")

    for message in reversed(st.session_state.chat_history):
        with st.chat_message("user"):
            st.write(message["question"])

        with st.chat_message("assistant"):
            st.write(message["answer"])


with tab_candidates:
    st.subheader("Resume Database")

    candidate_rows = [
        {
            "Candidate ID": candidate.candidate_id,
            "Name": candidate.name,
            "Experience": candidate.experience_years,
            "Skills": ", ".join(candidate.skills),
            "Education": ", ".join(candidate.education),
        }
        for candidate in candidates
    ]

    st.dataframe(
        pd.DataFrame(candidate_rows),
        width='stretch',
        hide_index=True,
    )

    st.caption(
        "The database currently contains fictional sample candidates "
        "for demonstration and testing."
    )

