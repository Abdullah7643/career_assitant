from pydantic import BaseModel, Field


class InterviewQuestion(BaseModel):
    question: str
    reason: str


class InterviewQuestionsResult(BaseModel):
    technical_questions: list[InterviewQuestion] = Field(
        default_factory=list
    )

    behavioral_questions: list[InterviewQuestion] = Field(
        default_factory=list
    )

    resume_based_questions: list[InterviewQuestion] = Field(
        default_factory=list
    )

    gap_questions: list[InterviewQuestion] = Field(
        default_factory=list
    )


class InterviewQuestionsResponse(
    InterviewQuestionsResult
):
    resume_id: int
    job_id: int