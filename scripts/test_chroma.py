from app.rag.chroma_service import ChromaService


chroma_service = ChromaService()

resume_text = """
Python developer with experience in FastAPI,
SQLAlchemy, MySQL, ETL pipelines and AI integration.
"""

chroma_service.add_resume(
    resume_id=1,
    resume_text=resume_text,
    metadata={
        "candidate_name": "Test Candidate",
        "professional_title": "Python Developer",
    },
)

print("Resume embedding stored successfully")
print(chroma_service.collection.count())