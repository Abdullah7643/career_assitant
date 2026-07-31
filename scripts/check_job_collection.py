from collections import Counter

from app.rag.chroma_service import ChromaService


chroma_service = ChromaService()

result = chroma_service.job_collection.get(
    include=["metadatas"]
)

metadatas = result["metadatas"]

print("Total embedded jobs:", len(result["ids"]))

title_counts = Counter()

for metadata in metadatas:
    title = metadata.get("job_title", "").lower()

    if "teacher" in title:
        title_counts["teacher"] += 1
    elif "lecturer" in title:
        title_counts["lecturer"] += 1
    elif "tutor" in title:
        title_counts["tutor"] += 1
    elif "education" in title:
        title_counts["education"] += 1
    elif "admin" in title:
        title_counts["admin"] += 1
    elif "account" in title:
        title_counts["accounting"] += 1
    elif "sales" in title:
        title_counts["sales"] += 1
    else:
        title_counts["other"] += 1

print("\nApproximate title distribution:")

for category, count in title_counts.items():
    print(f"{category}: {count}")