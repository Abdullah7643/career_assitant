from fastapi import APIRouter, Depends, HTTPException, Query

from app.dependencies import get_chroma_service
from app.rag.chroma_service import ChromaService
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
    service = RecommendationService(
        chroma_service=chroma_service
    )

    try:
        recommendations = service.recommend_jobs(
            resume_id=resume_id,
            limit=limit,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    return {
        "resume_id": resume_id,
        "recommendations": recommendations,
    }