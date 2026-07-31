from fastapi import APIRouter, HTTPException

from app.db.session import SessionLocal
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.match_analysis import MatchAnalysisResponse
from app.services.llm.factory import llm_provider
from app.services.match_analysis_service import (
    MatchAnalysisService,
)


router = APIRouter(
    prefix="/match-analysis",
    tags=["Match Analysis"],
)


@router.get(
    "/resumes/{resume_id}/jobs/{job_id}",
    response_model=MatchAnalysisResponse,
)
def analyze_resume_job_match(
    resume_id: int,
    job_id: int,
):
    db = SessionLocal()

    try:
        resume_repository = ResumeRepository(db)
        job_repository = JobRepository(db)

        service = MatchAnalysisService(
            resume_repository=resume_repository,
            job_repository=job_repository,
            llm_provider=llm_provider,
        )

        result = service.analyze_match(
            resume_id=resume_id,
            job_id=job_id,
        )

        return MatchAnalysisResponse(
            resume_id=resume_id,
            job_id=job_id,
            **result.model_dump(),
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    finally:
        db.close()