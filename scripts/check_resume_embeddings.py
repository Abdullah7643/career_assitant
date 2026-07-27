from app.rag.chroma_service import ChromaService


chroma_service = ChromaService()

result = chroma_service.resume_collection.get(
    include=["metadatas"]
)

print("Embedded IDs:", result["ids"])
print("Metadata:", result["metadatas"])