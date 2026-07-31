import json
import re

from app.models.job import Job
from app.models.resume import Resume
from app.repositories.job_repository import JobRepository
from app.repositories.resume_repository import ResumeRepository
from app.schemas.match_analysis import MatchAnalysisResult
from app.services.llm.base import LLMProvider


class MatchAnalysisService:
    def __init__(
        self,
        resume_repository: ResumeRepository,
        job_repository: JobRepository,
        llm_provider: LLMProvider,
    ):
        self.resume_repository = resume_repository
        self.job_repository = job_repository
        self.llm_provider = llm_provider

    def analyze_match(
        self,
        resume_id: int,
        job_id: int,
    ) -> MatchAnalysisResult:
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
            max_new_tokens=1200,
            enable_thinking=False,
        )

        json_text = self._extract_json(
            response_text
        )

        return MatchAnalysisResult.model_validate_json(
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
            "certifications": (
                resume.certifications
            ),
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

        return f"""
        Analyze how well the candidate's resume matches the job.

        Rules:
        - Use only information present in the resume and job.
        - Do not invent candidate skills or experience.
        - matched_skills must contain skills supported by both the resume
        and the job requirements.
        - missing_skills must contain important job skills or requirements
        that are not shown in the resume.
        - strengths must explain relevant candidate advantages.
        - weaknesses must explain important gaps or concerns.
        - Keep list items short and specific.
        - match_summary should briefly explain the overall match.
        - recommendation should give practical application advice.
        - Return empty lists when no items are found.
        - Return only valid JSON matching the supplied schema.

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