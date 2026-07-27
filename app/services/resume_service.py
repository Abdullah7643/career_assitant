from app.models.resume import Resume
from app.repositories.resume_repository import ResumeRepository
from app.schemas.resume import ResumeData


class ResumeService:
    def __init__(self, repository: ResumeRepository):
        self.repository = repository

    def save_parsed_resume(
        self,
        filename: str,
        parsed_resume: ResumeData,
    ) -> Resume:
        resume = Resume(
            filename=filename,
            candidate_name=parsed_resume.candidate_name,
            email=parsed_resume.email,
            phone=parsed_resume.phone,
            location=parsed_resume.location,
            professional_title=parsed_resume.professional_title,
            summary=parsed_resume.summary,
            skills=parsed_resume.skills,
            education=[
                item.model_dump()
                for item in parsed_resume.education
            ],
            experience=[
                item.model_dump()
                for item in parsed_resume.experience
            ],
            certifications=parsed_resume.certifications,
            projects=parsed_resume.projects,
            languages=parsed_resume.languages,
        )

        try:
            self.repository.add(resume)
            self.repository.commit()
            self.repository.refresh(resume)

            return resume

        except Exception:
            self.repository.rollback()
            raise

    def get_resume(self,resume_id: int,) -> Resume | None:
        return self.repository.get_by_id(resume_id)
    
    def get_all_resumes(self,limit: int = 100,) -> list[Resume]:
        return self.repository.get_all(limit)