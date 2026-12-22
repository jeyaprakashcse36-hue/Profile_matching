from app.agent.matching_agent import recruitment_agent


JOB_DESCRIPTION = """
Job Title: Python Backend Developer
Requirements:
- 3+ years of experience
- Python, Django, SQL
- Nice to have: AWS, Docker
"""


def test_graph_generates_shortlist_report():
    result = recruitment_agent.invoke({
        "job_description": JOB_DESCRIPTION,
        "conversation_history": [],
        "iteration": 0,
    })

    assert result["status"] == "Shortlist report generated"
    assert len(result["shortlist"]) == 3
    assert "RECRUITMENT SHORTLIST" in result["report"]


def test_graph_ranks_arun_first():
    result = recruitment_agent.invoke({
        "job_description": JOB_DESCRIPTION,
        "conversation_history": [],
        "iteration": 0,
    })

    assert result["shortlist"][0].candidate_name == "Arun Kumar"


def test_graph_tracks_conversation_history():
    result = recruitment_agent.invoke({
        "job_description": JOB_DESCRIPTION,
        "conversation_history": [],
        "iteration": 0,
    })

    assert len(result["conversation_history"]) == 2
    assert result["conversation_history"][0]["role"] == "user"
    assert result["conversation_history"][1]["role"] == "assistant"


def test_graph_accepts_updated_job_description():
    updated_jd = """
    Job Title: Python Developer
    Requirements:
    - 2+ years of experience
    - Python, Flask, PostgreSQL
    """

    result = recruitment_agent.invoke({
        "job_description": JOB_DESCRIPTION,
        "updated_job_description": updated_jd,
        "conversation_history": [],
        "iteration": 0,
    })

    assert result["requirements"].job_title == "Python Developer"
    assert "flask" in result["requirements"].must_have_skills
    assert result["shortlist"][0].candidate_name == "Karthik Raj"


def test_graph_applies_recruiter_feedback():
    result = recruitment_agent.invoke({
        "job_description": JOB_DESCRIPTION,
        "feedback": "Updated role: Python Developer requiring 2 years experience, Python and Flask.",
        "conversation_history": [],
        "iteration": 0,
    })

    assert result["iteration"] == 2
    assert "flask" in result["requirements"].must_have_skills
    assert result["shortlist"][0].candidate_name == "Karthik Raj"
