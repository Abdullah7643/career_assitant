import pandas as pd
from app.models.job import Job
from app.repositories.job_repository import JobRepository

class JobImportService:
    def __init__(self, repository: JobRepository):
        self.repository = repository

    def import_from_csv(self, csv_path: str, limit: int = 10) -> int:
        dataframe = pd.read_csv(csv_path, nrows=limit)

        dataframe = dataframe.rename(
            columns={
                "type": "employment_type",
                "listingDate": "listing_date",
            }
        )

        dataframe["listing_date"] = pd.to_datetime(
            dataframe["listing_date"],
            errors="coerce",
        )

        imported_count = 0

        try:
            for _, row in dataframe.iterrows():
                job = Job(
                    job_id=int(row["job_id"]),
                    job_title=row["job_title"],
                    company=self._clean_value(row["company"]),
                    descriptions=self._clean_value(row["descriptions"]),
                    location=self._clean_value(row["location"]),
                    category=self._clean_value(row["category"]),
                    subcategory=self._clean_value(row["subcategory"]),
                    role=self._clean_value(row["role"]),
                    employment_type=self._clean_value(
                        row["employment_type"]
                    ),
                    salary=self._clean_value(row["salary"]),
                    listing_date=(
                        None
                        if pd.isna(row["listing_date"])
                        else row["listing_date"].to_pydatetime()
                    ),
                )

                self.repository.add(job)
                imported_count += 1

            self.repository.commit()
            return imported_count

        except Exception:
            self.repository.rollback()
            raise

    @staticmethod
    def _clean_value(value):
        if pd.isna(value):
            return None

        return value