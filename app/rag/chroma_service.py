import chromadb

from app.rag.embedding_service import EmbeddingService


class ChromaService:
    def __init__(
        self,
        persist_directory: str = "storage/chroma",
    ):
        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.resume_collection = (
            self.client.get_or_create_collection(
                name="resumes"
            )
        )

        self.job_collection = (
            self.client.get_or_create_collection(
                name="jobs"
            )
        )

        self.embedding_service = EmbeddingService()

    def add_resume(
        self,
        resume_id: int,
        resume_text: str,
        metadata: dict | None = None,
    ) -> None:
        embedding = self.embedding_service.generate_embedding(
            resume_text
        )

        self.resume_collection.upsert(
            ids=[str(resume_id)],
            documents=[resume_text],
            embeddings=[embedding],
            metadatas=[metadata or {}],
        )

    def add_job(
        self,
        job_id: int,
        job_text: str,
        metadata: dict | None = None,
    ) -> None:
        embedding = self.embedding_service.generate_embedding(
            job_text
        )

        self.job_collection.upsert(
            ids=[str(job_id)],
            documents=[job_text],
            embeddings=[embedding],
            metadatas=[metadata or {}],
        )

    def search_jobs(
        self,
        query_text: str,
        limit: int = 5,
    ) -> dict:
        query_embedding = (
            self.embedding_service.generate_embedding(
                query_text
            )
        )

        return self.job_collection.query(
            query_embeddings=[query_embedding],
            n_results=limit,
            include=[
                "documents",
                "metadatas",
                "distances",
            ],
        )

    def get_resume_document(
        self,
        resume_id: int,
    ) -> str | None:
        result = self.resume_collection.get(
            ids=[str(resume_id)],
            include=["documents"],
        )

        documents = result.get("documents", [])

        if not documents:
            return None

        return documents[0]

    def add_jobs_batch(
        self,
        jobs: list[dict],
    ) -> None:
        if not jobs:
            return

        texts = [
            job["job_text"]
            for job in jobs
        ]

        embeddings = (
            self.embedding_service.generate_embeddings(
                texts=texts,
                batch_size=64,
            )
        )

        self.job_collection.upsert(
            ids=[
                str(job["job_id"])
                for job in jobs
            ],
            documents=texts,
            embeddings=embeddings,
            metadatas=[
                job["metadata"]
                for job in jobs
            ],
        )