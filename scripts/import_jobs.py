from app.db.session import SessionLocal
from app.repositories.job_repository import JobRepository
from app.services.job_import_service import JobImportService


CSV_PATH = "data/jobs/jobstreet_all_job_dataset.csv"


def main():
    database = SessionLocal()
    repository = JobRepository(database)
    service = JobImportService(repository)

    try:
        imported_count = service.import_from_csv(
            csv_path=CSV_PATH,
            limit=5000,
        )

        print(f"{imported_count} jobs imported successfully.")

    finally:
        database.close()


if __name__ == "__main__":
    main()