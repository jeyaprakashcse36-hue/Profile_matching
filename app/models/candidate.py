
from pydantic import BaseModel, Field
from typing import Optional


class CandidateProfile(BaseModel):
    candidate_id: str
    name: str

    email: Optional[str] = None
    phone: Optional[str] = None

    skills: list[str] = Field(default_factory=list)
    experience_years: float = 0.0

    education: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)

    resume_path: Optional[str] = None
    resume_text: str = ""

    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)


class JobRequirements(BaseModel):
    job_title: str = "Not specified"

    must_have_skills: list[str] = Field(default_factory=list)
    nice_to_have_skills: list[str] = Field(default_factory=list)

    minimum_experience: float = 0.0
    preferred_experience: float = 0.0

    education_requirements: list[str] = Field(default_factory=list)

    additional_requirements: list[str] = Field(default_factory=list)


class CandidateMatch(BaseModel):
    candidate_id: str
    candidate_name: str

    overall_score: float

    must_have_score: float
    nice_to_have_score: float
    experience_score: float

    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)

    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)

    ranking: int = 0
