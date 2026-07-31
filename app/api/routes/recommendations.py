from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)

from app.db.session import SessionLocal
from app.dependencies import get_chroma_service
from app.rag.chroma_service import ChromaService
from app.repositories.job_repository import JobRepository
from app.services.recommendation_service import (
    RecommendationService,
)


router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"],
)


@router.get("/{resume_id}")
def recommend_jobs(
    resume_id: int,
    limit: int = Query(
        default=5,
        ge=1,
        le=50,
    ),
    chroma_service: ChromaService = Depends(
        get_chroma_service
    ),
):
    db = SessionLocal()

    try:
        job_repository = JobRepository(db)

        service = RecommendationService(
            chroma_service=chroma_service,
            job_repository=job_repository,
        )

        recommendations = service.recommend_jobs(
            resume_id=resume_id,
            limit=limit,
        )

        return {
            "resume_id": resume_id,
            "recommendations": recommendations,
            "message": (
                None
                if recommendations
                else "No sufficiently relevant jobs were found"
            ),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    finally:
        db.close()