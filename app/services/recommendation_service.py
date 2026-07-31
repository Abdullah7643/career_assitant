from app.rag.chroma_service import ChromaService
from app.repositories.job_repository import JobRepository


MAX_DISTANCE = 0.8


class RecommendationService:
    def __init__(
        self,
        chroma_service: ChromaService,
        job_repository: JobRepository,
    ):
        self.chroma_service = chroma_service
        self.job_repository = job_repository

    def recommend_jobs(
        self,
        resume_id: int,
        limit: int = 5,
    ) -> list[dict]:
        resume_text = (
            self.chroma_service.get_resume_document(
                resume_id
            )
        )

        if resume_text is None:
            raise ValueError(
                "Resume embedding not found"
            )

        results = self.chroma_service.search_jobs(
            query_text=resume_text,
            limit=limit,
        )

        job_ids = results["ids"][0]
        distances = results["distances"][0]

        accepted_results: list[tuple[int, float]] = []

        for job_id, distance in zip(
            job_ids,
            distances,
        ):
            if distance > MAX_DISTANCE:
                continue

            accepted_results.append(
                (
                    int(job_id),
                    float(distance),
                )
            )

        if not accepted_results:
            return []

        accepted_job_ids = [
            job_id
            for job_id, _ in accepted_results
        ]

        jobs = self.job_repository.get_by_ids(
            accepted_job_ids
        )

        distances_by_job_id = {
            job_id: distance
            for job_id, distance in accepted_results
        }

        recommendations: list[dict] = []

        for job in jobs:
            recommendations.append(
                {
                    "job_id": job.job_id,
                    "job_title": job.job_title,
                    "company": job.company,
                    "location": job.location,
                    "category": job.category,
                    "subcategory": job.subcategory,
                    "role": job.role,
                    "employment_type": (
                        job.employment_type
                    ),
                    "salary": job.salary,
                    "listing_date": job.listing_date,
                    "description": job.descriptions,
                    "distance": distances_by_job_id[
                        job.job_id
                    ],
                }
            )

        return recommendations