from fastapi import APIRouter, Depends, HTTPException

from app.db.session import SessionLocal
from app.dependencies import get_chroma_service
from app.rag.chroma_service import ChromaService
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.assistant import (
    AssistantChatRequest,
    AssistantChatResponse,
)
from app.services.assistant_service import AssistantService
from app.services.llm.factory import llm_provider


router = APIRouter(
    prefix="/assistant",
    tags=["Assistant"],
)


@router.post(
    "/chat",
    response_model=AssistantChatResponse,
)
def assistant_chat(
    request: AssistantChatRequest,
    chroma_service: ChromaService = Depends(
        get_chroma_service
    ),
):
    db = SessionLocal()

    try:
        resume_repository = ResumeRepository(db)
        job_repository = JobRepository(db)

        service = AssistantService(
            resume_repository=resume_repository,
            job_repository=job_repository,
            chroma_service=chroma_service,
            llm_provider=llm_provider,
        )

        result = service.process_message(
            user_message=request.message
        )

        return AssistantChatResponse(
            **result
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    finally:
        db.close()