from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.job import Job
from app.rag.chroma_service import ChromaService
from app.rag.job_text_builder import build_job_embedding_text


LIMIT = 5000

db = SessionLocal()
chroma_service = ChromaService()

try:
    statement = select(Job).limit(LIMIT)

    result = db.execute(statement)

    jobs = result.scalars().all()

    for job in jobs:
        job_text = build_job_embedding_text(job)

        if not job_text.strip():
            continue

        chroma_service.add_job(
            job_id=job.job_id,
            job_text=job_text,
            metadata={
                "job_id": job.job_id,
                "job_title": job.job_title,
                "company": job.company or "",
                "location": job.location or "",
            },
        )

        print(
            f"Embedded job {job.job_id}: "
            f"{job.job_title}"
        )

    print(
        "Total job embeddings:",
        chroma_service.job_collection.count(),
    )

finally:
    db.close()