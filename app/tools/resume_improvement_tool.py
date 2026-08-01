from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.resume_improvement import (
    ResumeImprovementResult,
)
from app.services.llm.base import LLMProvider
from app.services.resume_improvement_service import (
    ResumeImprovementService,
)


def generate_resume_improvements_tool(
    resume_id: int,
    job_id: int,
    resume_repository: ResumeRepository,
    job_repository: JobRepository,
    llm_provider: LLMProvider,
) -> ResumeImprovementResult:
    service = ResumeImprovementService(
        resume_repository=resume_repository,
        job_repository=job_repository,
        llm_provider=llm_provider,
    )

    return service.generate_improvements(
        resume_id=resume_id,
        job_id=job_id,
    )