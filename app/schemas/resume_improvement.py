from pydantic import BaseModel, Field


class ResumeImprovementResult(BaseModel):
    summary_suggestions: list[str] = Field(
        default_factory=list
    )

    skills_to_highlight: list[str] = Field(
        default_factory=list
    )

    missing_keywords: list[str] = Field(
        default_factory=list
    )

    experience_suggestions: list[str] = Field(
        default_factory=list
    )

    general_recommendations: list[str] = Field(
        default_factory=list
    )

    improved_summary: str | None = None


class ResumeImprovementResponse(
    ResumeImprovementResult
):
    resume_id: int
    job_id: int