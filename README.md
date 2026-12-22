\# Recruitment Matching Agent



An AI-assisted recruitment screening application built with Python, LangGraph, Pydantic and Streamlit.



\## Features

\- Job description requirement extraction.

\- Resume ingestion from PDF, DOCX and TXT.

\- Candidate skill and experience matching.

\- Explainable candidate ranking.

\- Multi-round candidate screening.

\- Recruiter assistant and candidate comparison.

\- Interview question generation.

\- Human-in-the-loop decisions.



\## Architecture



```mermaid

flowchart TD

&#x20;   A\[Recruiter] --> B\[Streamlit UI]

&#x20;   B --> C\[Job Description]

&#x20;   C --> D\[Requirement Extractor]

&#x20;   D --> E\[Job Requirements]

&#x20;   E --> F\[Candidate Scorer]

&#x20;   G\[Resume Ingestion] --> H\[Candidate Profiles]

&#x20;   H --> F

&#x20;   F --> I\[Candidate Ranking]

&#x20;   I --> J\[Multi-Round Screening]

&#x20;   J --> K\[Deep Candidate Analysis]

&#x20;   K --> L\[Screening Report]

&#x20;   L --> B

&#x20;   B --> M\[Recruiter Assistant]

&#x20;   M --> N\[Candidate Comparison]

&#x20;   M --> O\[Interview Questions]

```



\## LangGraph Workflow



```mermaid

flowchart TD

&#x20;   A((START)) --> B\[Parse Job Description]

&#x20;   B --> C\[Extract Requirements]

&#x20;   C --> D\[Search Resumes]

&#x20;   D --> E\[Rank Candidates]

&#x20;   E --> F\[Generate Report]

&#x20;   F --> G{Recruiter Feedback?}

&#x20;   G -->|Yes| H\[Process Feedback]

&#x20;   H --> C

&#x20;   G -->|No| I((END))

```



\## Scoring Model



| Component | Weight |

|---|---:|

| Mandatory skills | 50% |

| Preferred skills | 15% |

| Experience | 35% |



\## Run Application



```powershell

python -m streamlit run app/ui/streamlit\_app.py

```



Open http://localhost:8501.



\## Run Tests



```powershell

python -m pytest tests -v

```



Verified test baseline: \*\*44 passed\*\*.



\## Current Limitations

\- Local resume retrieval.

\- Scanned PDF OCR not supported.

\- Recruiter chat uses deterministic query routing.

\- Scoring is a baseline model requiring further validation.

\- Sample candidates are fictional.



\## Responsible Recruitment



The application supports recruiter decision-making and does not automate hiring decisions. All recommendations require human review.



\## Technology



Python, LangGraph, Streamlit, Pydantic, Pandas and Pytest.



