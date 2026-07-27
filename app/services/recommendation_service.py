from app.rag.chroma_service import ChromaService


class RecommendationService:
    def __init__(
        self,
        chroma_service: ChromaService,
    ):
        self.chroma_service = chroma_service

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

        recommendations: list[dict] = []

        job_ids = results["ids"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for job_id, metadata, distance in zip(
            job_ids,
            metadatas,
            distances,
        ):
            recommendations.append(
                {
                    "job_id": int(job_id),
                    "job_title": metadata.get(
                        "job_title"
                    ),
                    "company": metadata.get(
                        "company"
                    ),
                    "location": metadata.get(
                        "location"
                    ),
                    "distance": distance,
                }
            )

        return recommendations