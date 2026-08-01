from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.match_analysis import MatchAnalysisResult
from app.services.llm.base import LLMProvider
from app.services.match_analysis_service import (
    MatchAnalysisService,
)


def analyze_match_tool(
    resume_id: int,
    job_id: int,
    resume_repository: ResumeRepository,
    job_repository: JobRepository,
    llm_provider: LLMProvider,
) -> MatchAnalysisResult:
    service = MatchAnalysisService(
        resume_repository=resume_repository,
        job_repository=job_repository,
        llm_provider=llm_provider,
    )

    return service.analyze_match(
        resume_id=resume_id,
        job_id=job_id,
    )