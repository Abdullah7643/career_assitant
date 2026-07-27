from fastapi import APIRouter
from fastapi import HTTPException

from app.db.session import SessionLocal
from app.repositories.job_repository import JobRepository
from app.services.job_service import JobService
from app.schemas.job_schema import JobResponse, JobDetailResponse


router = APIRouter(
    prefix="/jobs",
    tags=['Jobs']
)


@router.get("/",response_model=list[JobResponse])
def get_jobs(limit: int = 10):
    database = SessionLocal()

    try:
        repository = JobRepository(database)
        service = JobService(repository)

        return service.get_all_jobs(limit)

    finally:
        database.close()

@router.get("/{job_id}", response_model=JobDetailResponse)
def get_job(job_id: int):
    database = SessionLocal()

    try:
        repository = JobRepository(database)
        service = JobService(repository)

        job = service.get_job_by_id(job_id)

        if job is None:
            raise HTTPException(
                status_code=404,
                detail="Job not found"
            )

        return job

    finally:
        database.close()