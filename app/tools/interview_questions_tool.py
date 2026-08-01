from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.interview import InterviewQuestionsResult
from app.services.interview_service import InterviewService
from app.services.llm.base import LLMProvider


def generate_interview_questions_tool(
    resume_id: int,
    job_id: int,
    resume_repository: ResumeRepository,
    job_repository: JobRepository,
    llm_provider: LLMProvider,
) -> InterviewQuestionsResult:
    service = InterviewService(
        resume_repository=resume_repository,
        job_repository=job_repository,
        llm_provider=llm_provider,
    )

    return service.generate_questions(
        resume_id=resume_id,
        job_id=job_id,
    )