from fastapi import APIRouter, HTTPException

from app.db.session import SessionLocal
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.interview import InterviewQuestionsResponse
from app.services.interview_service import InterviewService
from app.services.llm.factory import llm_provider


router = APIRouter(
    prefix="/interviews",
    tags=["Interviews"],
)


@router.get(
    "/resumes/{resume_id}/jobs/{job_id}/questions",
    response_model=InterviewQuestionsResponse,
)
def generate_interview_questions(
    resume_id: int,
    job_id: int,
):
    db = SessionLocal()

    try:
        resume_repository = ResumeRepository(db)
        job_repository = JobRepository(db)

        service = InterviewService(
            resume_repository=resume_repository,
            job_repository=job_repository,
            llm_provider=llm_provider,
        )

        result = service.generate_questions(
            resume_id=resume_id,
            job_id=job_id,
        )

        return InterviewQuestionsResponse(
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