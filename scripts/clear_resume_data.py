from sqlalchemy import text

from app.db.session import SessionLocal
from app.rag.chroma_service import ChromaService


def clear_mysql_resumes() -> None:
    db = SessionLocal()

    try:
        # TRUNCATE removes all rows and resets AUTO_INCREMENT.
        db.execute(text("TRUNCATE TABLE resumes"))
        db.commit()

        print("MySQL resume records removed.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def clear_chroma_resumes() -> None:
    chroma_service = ChromaService()

    result = chroma_service.resume_collection.get()

    resume_ids = result["ids"]

    if resume_ids:
        chroma_service.resume_collection.delete(
            ids=resume_ids
        )

        print(
            f"Removed {len(resume_ids)} resume embeddings "
            "from ChromaDB."
        )
    else:
        print("The ChromaDB resumes collection is already empty.")


def main() -> None:
    clear_mysql_resumes()
    clear_chroma_resumes()

    print("Resume data cleanup completed.")


if __name__ == "__main__":
    main()