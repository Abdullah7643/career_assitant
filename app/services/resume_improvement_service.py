import json
import re

from app.models.job import Job
from app.models.resume import Resume
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.resume_improvement import (
    ResumeImprovementResult,
)
from app.services.llm.base import LLMProvider


class ResumeImprovementService:
    def __init__(
        self,
        resume_repository: ResumeRepository,
        job_repository: JobRepository,
        llm_provider: LLMProvider,
    ):
        self.resume_repository = resume_repository
        self.job_repository = job_repository
        self.llm_provider = llm_provider

    def generate_improvements(
        self,
        resume_id: int,
        job_id: int,
    ) -> ResumeImprovementResult:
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

        return (
            ResumeImprovementResult
            .model_validate_json(json_text)
        )

    def _build_prompt(
        self,
        resume: Resume,
        job: Job,
    ) -> str:
        resume_data = {
            "candidate_name": resume.candidate_name,
            "professional_title": (
                resume.professional_title
            ),
            "summary": resume.summary,
            "skills": resume.skills,
            "education": resume.education,
            "experience": resume.experience,
            "certifications": resume.certifications,
            "projects": resume.projects,
            "languages": resume.languages,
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
            ResumeImprovementResult
            .model_json_schema()
        )

        return f"""
Analyze the resume against the target job and provide practical
resume improvement suggestions.

Rules:
- Use only information present in the resume and job.
- Do not invent candidate experience, qualifications, or achievements.
- Do not tell the candidate to claim skills they do not have.
- skills_to_highlight must contain existing resume skills that are
  especially relevant to the job.
- missing_keywords may contain important terms from the job that are
  not shown in the resume.
- Clearly distinguish missing keywords from skills the candidate
  actually possesses.
- experience_suggestions should explain how existing experience
  descriptions could be made clearer or more relevant.
- Suggest measurable achievements only when recommending that the
  candidate add real numbers they can verify.
- improved_summary must use only facts supported by the resume.
- Keep suggestions specific to the target job.
- Avoid duplicate recommendations.
- Return empty lists when no suggestions are available.
- Return only valid JSON matching the supplied schema.

JSON schema:

{json.dumps(schema, indent=2)}

Resume:

{json.dumps(resume_data, indent=2, default=str)}

Target job:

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