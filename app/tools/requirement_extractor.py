
import re

from app.models.candidate import JobRequirements


KNOWN_SKILLS = [
    "python",
    "java",
    "javascript",
    "typescript",
    "react",
    "angular",
    "node.js",
    "django",
    "fastapi",
    "flask",
    "sql",
    "postgresql",
    "mysql",
    "mongodb",
    "redis",
    "aws",
    "azure",
    "gcp",
    "docker",
    "kubernetes",
    "machine learning",
    "deep learning",
    "langchain",
    "langgraph",
    "rag",
    "tensorflow",
    "pytorch",
    "pandas",
    "numpy",
]


def extract_requirements(jd: str) -> JobRequirements:
    if not jd or not jd.strip():
        raise ValueError("Job description cannot be empty")

    text = jd.lower()

    must_have = []
    nice_to_have = []

    for skill in KNOWN_SKILLS:
        if skill not in text:
            continue

        escaped_skill = re.escape(skill)

        nice_patterns = [
            rf"(?:nice to have|preferred|bonus|optional|good to have)"
            rf".{{0,100}}?\b{escaped_skill}\b"
        ]

        is_nice = any(
            re.search(pattern, text)
            for pattern in nice_patterns
        )

        if is_nice:
            nice_to_have.append(skill)
        else:
            must_have.append(skill)

    experience_patterns = [
        r"(\d+(?:\.\d+)?)\s*\+?\s*(?:years|yrs)\s+"
        r"(?:of\s+)?(?:relevant\s+)?experience"
    ]

    experience = 0.0

    for pattern in experience_patterns:
        match = re.search(pattern, text)

        if match:
            experience = float(match.group(1))
            break

    title_match = re.search(
        r"(?:job title|position|role)\s*:\s*([^\n]+)",
        jd,
        re.IGNORECASE
    )

    job_title = (
        title_match.group(1).strip()
        if title_match
        else "Not specified"
    )

    return JobRequirements(
        job_title=job_title,
        must_have_skills=must_have,
        nice_to_have_skills=nice_to_have,
        minimum_experience=experience,
        preferred_experience=experience
    )
