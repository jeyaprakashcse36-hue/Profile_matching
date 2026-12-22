from app.agent.recruiter_chat import recruiter_chat_agent


JOB_DESCRIPTION = """
Job Title: Python Backend Developer
Requirements:
- 3+ years of experience
- Python, Django, SQL
- Nice to have: AWS, Docker
"""


def test_compare_top_three_candidates():
    result = recruiter_chat_agent.invoke({
        "query": "Compare top 3 candidates",
        "job_description": JOB_DESCRIPTION,
    })

    assert result["action"] == "comparison"
    assert "CANDIDATE COMPARISON" in result["response"]
    assert "Arun Kumar" in result["response"]


def test_compare_named_candidates():
    result = recruiter_chat_agent.invoke({
        "query": "Compare ARUN_KUMAR and PRIYA_SHARMA",
        "job_description": JOB_DESCRIPTION,
    })

    assert result["action"] == "comparison"
    assert "Arun Kumar" in result["response"]
    assert "Priya Sharma" in result["response"]


def test_explain_candidate_ranking():
    result = recruiter_chat_agent.invoke({
        "query": "Why did Arun Kumar rank higher than Priya Sharma?",
        "job_description": JOB_DESCRIPTION,
    })

    assert result["action"] == "comparison"
    assert "Overall score" in result["response"]
    assert "Ranking:" in result["response"]


def test_generate_interview_questions():
    result = recruiter_chat_agent.invoke({
        "query": "Generate interview questions for Arun Kumar",
    })

    assert result["action"] == "interview_questions"
    assert "INTERVIEW QUESTIONS" in result["response"]
    assert "Python" in result["response"]


def test_unknown_query():
    result = recruiter_chat_agent.invoke({
        "query": "Tell me a joke",
    })

    assert result["action"] == "unknown"


def test_top_candidates_requires_job_description():
    result = recruiter_chat_agent.invoke({
        "query": "Compare top 3 candidates",
    })

    assert "job description first" in result["response"]
