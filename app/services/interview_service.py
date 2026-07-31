import json
import re

from app.models.job import Job
from app.models.resume import Resume
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.interview import InterviewQuestionsResult
from app.services.llm.base import LLMProvider


class InterviewService:
    def __init__(
        self,
        resume_repository: ResumeRepository,
        job_repository: JobRepository,
        llm_provider: LLMProvider,
    ):
        self.resume_repository = resume_repository
        self.job_repository = job_repository
        self.llm_provider = llm_provider

    def generate_questions(
        self,
        resume_id: int,
        job_id: int,
    ) -> InterviewQuestionsResult:
        resume = self.resume_repository.get_by_id(
            resume_id
        )

        if resume is None:
            raise ValueError("Resume not found")

        job = self.job_repository.get_by_id(
            job_id
        )

        if job is None:
            raise ValueError("Job not found")

        prompt = self._build_prompt(
            resume=resume,
            job=job,
        )

        response_text = self.llm_provider.chat(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0,
            max_new_tokens=1800,
            enable_thinking=False,
        )

        json_text = self._extract_json(
            response_text
        )

        return InterviewQuestionsResult.model_validate_json(
            json_text
        )

    def _build_prompt(
        self,
        resume: Resume,
        job: Job,
    ) -> str:
        resume_data = {
            "professional_title": (
                resume.professional_title
            ),
            "summary": resume.summary,
            "skills": resume.skills,
            "education": resume.education,
            "experience": resume.experience,
            "certifications": resume.certifications,
            "projects": resume.projects,
        }

        job_data = {
            "job_title": job.job_title,
            "company": job.company,
            "location": job.location,
            "category": job.category,
            "subcategory": job.subcategory,
            "role": job.role,
            "employment_type": (
                job.employment_type
            ),
            "description": job.descriptions,
        }

        schema = (
            InterviewQuestionsResult.model_json_schema()
        )

        return f"""
Generate tailored interview questions for this candidate and job.

Generate exactly:
- 4 technical questions
- 3 behavioral questions
- 3 resume-based questions
- 2 gap questions

Rules:
- Use only information found in the resume and job data.
- Do not invent candidate experience or technologies.
- Avoid duplicate or very similar questions.
- Keep every question relevant to the job.
- Each question must include a short reason.
- Technical questions should test skills required by the job.
- Behavioral questions should test workplace behavior relevant to the role.
- Resume-based questions must reference actual resume experience,
  education, skills, certifications, or projects.
- Gap questions should explore important job requirements that are
  missing or unclear in the resume.
- Do not claim that a skill is missing unless the resume does not show it.
- Return only valid JSON.
- The output must match the supplied JSON schema exactly.

JSON schema:

{json.dumps(schema, indent=2)}

Resume:

{json.dumps(resume_data, indent=2, default=str)}

Job:

{json.dumps(job_data, indent=2, default=str)}
"""

    @staticmethod
    def _extract_json(
        response_text: str,
    ) -> str:
        cleaned = response_text.strip()

        code_block_match = re.search(
            r"```(?:json)?\s*(\{.*\})\s*```",
            cleaned,
            flags=re.DOTALL,
        )

        if code_block_match:
            return code_block_match.group(1)

        start = cleaned.find("{")
        end = cleaned.rfind("}")

        if start == -1 or end == -1:
            raise ValueError(
                "The LLM did not return valid JSON"
            )

        return cleaned[start:end + 1]