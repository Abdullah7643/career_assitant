from app.schemas.resume import ResumeData


def build_resume_embedding_text(
    resume: ResumeData,
) -> str:
    sections: list[str] = []

    if resume.professional_title:
        sections.append(
            f"Professional title: {resume.professional_title}"
        )

    if resume.summary:
        sections.append(
            f"Summary: {resume.summary}"
        )

    if resume.skills:
        sections.append(
            f"Skills: {', '.join(resume.skills)}"
        )

    if resume.education:
        education_lines: list[str] = []

        for item in resume.education:
            parts = [
                item.degree,
                item.field_of_study,
                item.institution,
            ]

            education_line = " - ".join(
                part for part in parts if part
            )

            if education_line:
                education_lines.append(education_line)

        if education_lines:
            sections.append(
                "Education:\n" + "\n".join(education_lines)
            )

    if resume.experience:
        experience_lines: list[str] = []

        for item in resume.experience:
            heading_parts = [
                item.job_title,
                item.company,
            ]

            heading = " at ".join(
                part for part in heading_parts if part
            )

            responsibilities = "; ".join(
                item.responsibilities
            )

            if heading and responsibilities:
                experience_lines.append(
                    f"{heading}: {responsibilities}"
                )
            elif heading:
                experience_lines.append(heading)
            elif responsibilities:
                experience_lines.append(responsibilities)

        if experience_lines:
            sections.append(
                "Experience:\n" + "\n".join(experience_lines)
            )

    if resume.certifications:
        sections.append(
            "Certifications: "
            + ", ".join(resume.certifications)
        )

    if resume.projects:
        sections.append(
            "Projects: "
            + ", ".join(resume.projects)
        )

    if resume.languages:
        sections.append(
            "Languages: "
            + ", ".join(resume.languages)
        )

    return "\n\n".join(sections)