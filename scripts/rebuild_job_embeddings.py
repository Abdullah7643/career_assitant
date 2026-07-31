from sqlalchemy import select

from app.db.session import SessionLocal
from app.models.job import Job
from app.rag.chroma_service import ChromaService
from app.rag.job_text_builder import (
    build_job_embedding_text,
)


DATABASE_BATCH_SIZE = 500


def reset_job_collection(
    chroma_service: ChromaService,
) -> None:
    try:
        chroma_service.client.delete_collection(
            name="jobs"
        )
        print("Old jobs collection removed.")

    except Exception:
        print(
            "Jobs collection did not exist "
            "or was already removed."
        )

    chroma_service.job_collection = (
        chroma_service.client.get_or_create_collection(
            name="jobs"
        )
    )


def build_job_record(job: Job) -> dict | None:
    job_text = build_job_embedding_text(job)

    if not job_text.strip():
        return None

    return {
        "job_id": job.job_id,
        "job_text": job_text,
        "metadata": {
            "job_id": job.job_id,
            "job_title": job.job_title or "",
            "company": job.company or "",
            "location": job.location or "",
            "category": job.category or "",
            "subcategory": job.subcategory or "",
            "role": job.role or "",
            "employment_type": (
                job.employment_type or ""
            ),
        },
    }


def main() -> None:
    db = SessionLocal()
    chroma_service = ChromaService()

    reset_job_collection(chroma_service)

    last_job_id = 0
    total_embedded = 0

    try:
        while True:
            statement = (
                select(Job)
                .where(Job.job_id > last_job_id)
                .order_by(Job.job_id)
                .limit(DATABASE_BATCH_SIZE)
            )

            jobs = (
                db.execute(statement)
                .scalars()
                .all()
            )

            if not jobs:
                break

            batch: list[dict] = []

            for job in jobs:
                record = build_job_record(job)

                if record is not None:
                    batch.append(record)

            chroma_service.add_jobs_batch(batch)

            total_embedded += len(batch)
            last_job_id = jobs[-1].job_id

            print(
                f"Embedded: {total_embedded} | "
                f"Last job ID: {last_job_id}"
            )

        print()
        print("Job embedding rebuild completed.")
        print(
            "Total jobs in ChromaDB:",
            chroma_service.job_collection.count(),
        )

    finally:
        db.close()


if __name__ == "__main__":
    main()