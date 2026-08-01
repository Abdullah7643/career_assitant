from typing import Literal

from pydantic import BaseModel, Field


AgentToolName = Literal[
    "recommend_jobs",
    "analyze_match",
    "generate_interview_questions",
    "generate_resume_improvements",
    "general_response",
]


class AgentDecision(BaseModel):
    tool: AgentToolName

    resume_id: int | None = None
    job_id: int | None = None

    limit: int = Field(
        default=5,
        ge=1,
        le=50,
    )

    message: str | None = None


class AssistantChatRequest(BaseModel):
    message: str


class AssistantChatResponse(BaseModel):
    tool_used: AgentToolName

    response: str

    data: dict | list | None = None