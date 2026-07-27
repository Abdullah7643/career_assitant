from app.models.job import Job


def build_job_embedding_text(job: Job) -> str:
    sections: list[str] = []

    if job.job_title:
        sections.append(
            f"Job title: {job.job_title}"
        )

    if job.company:
        sections.append(
            f"Company: {job.company}"
        )

    if job.location:
        sections.append(
            f"Location: {job.location}"
        )

    if job.category:
        sections.append(
            f"Category: {job.category}"
        )

    if job.subcategory:
        sections.append(
            f"Subcategory: {job.subcategory}"
        )

    if job.role:
        sections.append(
            f"Role: {job.role}"
        )

    if job.employment_type:
        sections.append(
            f"Employment type: {job.employment_type}"
        )

    if job.descriptions:
        sections.append(
            f"Description: {job.descriptions}"
        )

    return "\n\n".join(sections)