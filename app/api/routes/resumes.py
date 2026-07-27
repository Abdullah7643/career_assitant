from pathlib import Path
from uuid import uuid4

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile,
    Query,
)

from app.db.session import SessionLocal
from app.dependencies import get_chroma_service
from app.parsers.llm_resume_parser import (
    parse_resume_with_focused_extractors,
)
from app.parsers.pdf_parser import extract_text_from_pdf
from app.rag.chroma_service import ChromaService
from app.rag.resume_text_builder import (
    build_resume_embedding_text,
)
from app.repositories.resume_repository import ResumeRepository
from app.schemas.resume import ResumeResponse
from app.services.resume_service import ResumeService


router = APIRouter(
    prefix="/resumes",
    tags=["Resumes"],
)

UPLOAD_DIRECTORY = Path("storage/resumes")

UPLOAD_DIRECTORY.mkdir(
    parents=True,
    exist_ok=True,
)


@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    chroma_service: ChromaService = Depends(
        get_chroma_service
    ),
):
    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported",
        )

    unique_filename = f"{uuid4()}_{file.filename}"
    file_path = UPLOAD_DIRECTORY / unique_filename

    file_content = await file.read()

    with open(file_path, "wb") as saved_file:
        saved_file.write(file_content)

    resume_text = extract_text_from_pdf(
        str(file_path)
    )

    if not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text was found in the PDF",
        )

    parsed_resume = parse_resume_with_focused_extractors(
        resume_text
    )

    db = SessionLocal()

    try:
        repository = ResumeRepository(db)
        service = ResumeService(repository)

        saved_resume = service.save_parsed_resume(
            filename=unique_filename,
            parsed_resume=parsed_resume,
        )

        embedding_text = build_resume_embedding_text(
            parsed_resume
        )

        chroma_service.add_resume(
            resume_id=saved_resume.resume_id,
            resume_text=embedding_text,
            metadata={
                "resume_id": saved_resume.resume_id,
                "filename": saved_resume.filename,
                "candidate_name": (
                    saved_resume.candidate_name or ""
                ),
                "professional_title": (
                    saved_resume.professional_title or ""
                ),
            },
        )

        return {
            "message": (
                "Resume uploaded, saved, and embedded successfully"
            ),
            "resume_id": saved_resume.resume_id,
            "filename": saved_resume.filename,
            "parsed_resume": parsed_resume,
        }

    finally:
        db.close()


@router.get(
    "",
    response_model=list[ResumeResponse],
)
def get_resumes(
    limit: int = Query(
        default=100,
        ge=1,
        le=500,
    ),
):
    db = SessionLocal()

    try:
        repository = ResumeRepository(db)
        service = ResumeService(repository)

        return service.get_all_resumes(limit)

    finally:
        db.close()


@router.get(
    "/{resume_id}",
    response_model=ResumeResponse,
)
def get_resume(
    resume_id: int,
):
    db = SessionLocal()

    try:
        repository = ResumeRepository(db)
        service = ResumeService(repository)

        resume = service.get_resume(resume_id)

        if resume is None:
            raise HTTPException(
                status_code=404,
                detail="Resume not found",
            )

        return resume

    finally:
        db.close()