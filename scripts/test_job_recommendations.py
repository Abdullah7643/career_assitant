from app.rag.chroma_service import ChromaService


resume_text = """
IT expert programming skill Databases,
SQLAlchemy, MySQL, ETL pipelines, APIs,
data science, machine learning and AI integration.
"""

chroma_service = ChromaService()

results = chroma_service.search_jobs(
    query_text=resume_text,
    limit=5,
)

job_ids = results["ids"][0]
metadatas = results["metadatas"][0]
distances = results["distances"][0]

for job_id, metadata, distance in zip(
    job_ids,
    metadatas,
    distances,
):
    print()
    print("Job ID:", job_id)
    print("Title:", metadata.get("job_title"))
    print("Company:", metadata.get("company"))
    print("Location:", metadata.get("location"))
    print("Distance:", distance)