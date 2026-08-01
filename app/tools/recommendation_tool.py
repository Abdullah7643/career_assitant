from app.rag.chroma_service import ChromaService
from app.repositories.job_repository import JobRepository
from app.services.recommendation_service import (
    RecommendationService,
)


def recommend_jobs_tool(
    resume_id: int,
    limit: int,
    chroma_service: ChromaService,
    job_repository: JobRepository,
) -> list[dict]:
    service = RecommendationService(
        chroma_service=chroma_service,
        job_repository=job_repository,
    )

    return service.recommend_jobs(
        resume_id=resume_id,
        limit=limit,
    )