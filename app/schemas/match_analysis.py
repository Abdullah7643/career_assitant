from pydantic import BaseModel, Field


class MatchAnalysisResult(BaseModel):
    matched_skills: list[str] = Field(
        default_factory=list
    )

    missing_skills: list[str] = Field(
        default_factory=list
    )

    strengths: list[str] = Field(
        default_factory=list
    )

    weaknesses: list[str] = Field(
        default_factory=list
    )

    match_summary: str | None = None

    recommendation: str | None = None


class MatchAnalysisResponse(MatchAnalysisResult):
    resume_id: int
    job_id: int