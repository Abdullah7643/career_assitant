from app.rag.embedding_service import EmbeddingService


text = """
Python developer with experience in FastAPI,
SQLAlchemy, MySQL, ETL pipelines and AI integration.
"""

embedding_service = EmbeddingService()

embedding = embedding_service.generate_embedding(text)

print("Embedding dimensions:", len(embedding))
print("First five values:", embedding[:5])