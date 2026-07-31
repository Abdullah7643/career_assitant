from fastapi import APIRouter, HTTPException

from app.db.session import SessionLocal
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.resume_improvement import (
    ResumeImprovementResponse,
)
from app.services.llm.factory import llm_provider
from app.services.resume_improvement_service import (
    ResumeImprovementService,
)


router = APIRouter(
    prefix="/resume-improvements",
    tags=["Resume Improvements"],
)


@router.get(
    "/resumes/{resume_id}/jobs/{job_id}",
    response_model=ResumeImprovementResponse,
)
def generate_resume_improvements(
    resume_id: int,
    job_id: int,
):
    db = SessionLocal()

    try:
        resume_repository = ResumeRepository(db)
        job_repository = JobRepository(db)

        service = ResumeImprovementService(
            resume_repository=resume_repository,
            job_repository=job_repository,
            llm_provider=llm_provider,
        )

        result = service.generate_improvements(
            resume_id=resume_id,
            job_id=job_id,
        )

        return ResumeImprovementResponse(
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