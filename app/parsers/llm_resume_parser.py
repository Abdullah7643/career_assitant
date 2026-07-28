import json
import re
from typing import TypeVar

from pydantic import BaseModel

from app.schemas.resume import (
    CertificationsResult,
    EducationResult,
    ExperienceResult,
    LanguagesResult,
    ProfileResult,
    ProjectsResult,
    ResumeData,
    SkillsResult,
)
from app.services.llm.factory import llm_provider


ResultModel = TypeVar("ResultModel", bound=BaseModel)


def _remove_markdown_code_fence(response_text: str) -> str:
    cleaned = response_text.strip()

    match = re.fullmatch(
        r"```(?:json)?\\s*(.*?)\\s*```",
        cleaned,
        flags=re.DOTALL | re.IGNORECASE,
    )

    if match:
        return match.group(1).strip()

    return cleaned


def _extract_json_object(response_text: str) -> str:
    cleaned = _remove_markdown_code_fence(response_text)

    try:
        json.loads(cleaned)
        return cleaned
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    end = cleaned.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise ValueError(
            "The LLM response did not contain a JSON object.\\n"
            f"Response:\\n{response_text}"
        )

    extracted = cleaned[start : end + 1]

    try:
        json.loads(extracted)
    except json.JSONDecodeError as error:
        raise ValueError(
            "The LLM returned invalid JSON.\\n"
            f"Response:\\n{response_text}"
        ) from error

    return extracted


def _call_structured_llm(
    *,
    prompt: str,
    result_model: type[ResultModel],
    max_new_tokens: int = 1000,
) -> ResultModel:
    schema = json.dumps(
        result_model.model_json_schema(),
        indent=2,
    )

    response_text = llm_provider.chat(
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a resume information extraction system. "
                    "Return only one valid JSON object. Do not return markdown, "
                    "code fences, explanations, comments, or additional text. "
                    "The JSON must follow the supplied schema exactly."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"{prompt}\\n\\n"
                    "Required JSON schema:\\n"
                    f"{schema}\\n\\n"
                    "Return only the JSON object."
                ),
            },
        ],
        temperature=0,
        max_new_tokens=max_new_tokens,
        enable_thinking=False,
    )

    json_text = _extract_json_object(response_text)

    return result_model.model_validate_json(json_text)


def extract_skills_with_llm(resume_text: str) -> SkillsResult:
    prompt = f"""
Extract only the professional skills explicitly written in the resume.

Rules:
- Include skills from sections such as Skills, Skill Highlights,
  Core Qualifications, and Skills Used.
- Do not include certifications.
- Do not include education.
- Do not include projects.
- Do not include job responsibilities.
- Do not infer skills that are not explicitly written.
- Keep each skill short.
- Return an empty list if no skills are explicitly present.

Resume text:

{resume_text}
"""

    return _call_structured_llm(
        prompt=prompt,
        result_model=SkillsResult,
        max_new_tokens=600,
    )


def extract_education_with_llm(resume_text: str) -> EducationResult:
    prompt = f"""
Extract only the education qualifications explicitly written in the resume.

Rules:
- Extract every degree, diploma, certificate, or academic qualification.
- Do not include professional certifications such as OSHA or HAZWOPER.
- Do not include employment experience.
- Do not include skills.
- Do not invent missing information.
- Return null for fields that are not present.
- Keep the original dates when possible.
- Return an empty education list if no education is present.

Resume text:

{resume_text}
"""

    return _call_structured_llm(
        prompt=prompt,
        result_model=EducationResult,
        max_new_tokens=1000,
    )


def extract_experience_with_llm(
    resume_text: str,
) -> ExperienceResult:
    prompt = f"""
Extract only the employment history explicitly written in the resume.

Important structure rule:

A single employment entry normally contains:
- one employer
- one location
- one date range
- one primary job title
- several responsibilities

Do not create a separate employment entry for every responsibility,
temporary duty, or role mentioned inside the same employment block.

Rules:
- Extract one ExperienceItem for each distinct employer and date range.
- Use the employer name and date range to determine employment boundaries.
- Keep all duties belonging to the same employer and date range together.
- Do not use a complete responsibility sentence as job_title.
- A job title should be a short role name.
- If several role names appear within the same employment block,
  combine them into one job_title separated by " / ".
- company must contain the real employer name.
- Return null for placeholder employers such as Company Name,
  CompanyName, Employer Name, or Organization Name.
- Return null for placeholder locations such as City, State.
- Preserve the dates exactly as written in the resume.
- Preserve Current or Present as the end date.
- Do not invent missing information.
- Do not include education, projects, certifications, or skills.
- Do not repeat the job title inside responsibilities.
- Return an empty list when no employment history exists.

Resume text:

{resume_text}
"""

    return _call_structured_llm(
        prompt=prompt,
        result_model=ExperienceResult,
        max_new_tokens=1800,
    )


def extract_certifications_with_llm(
    resume_text: str,
) -> CertificationsResult:
    prompt = f"""
Extract only certifications, licences, and formal professional training
explicitly written in the resume.

Rules:
- Include professional certifications and licences.
- Include formal certification programs such as OSHA and HAZWOPER.
- Do not include general skills.
- Do not include software tools.
- Do not include education degrees.
- Do not include projects.
- Do not infer certifications that are not written.
- Keep each certification as a separate short item.
- Return an empty list if no certification is explicitly present.

Resume text:

{resume_text}
"""

    return _call_structured_llm(
        prompt=prompt,
        result_model=CertificationsResult,
        max_new_tokens=600,
    )


def extract_projects_with_llm(
    resume_text: str,
) -> ProjectsResult:
    prompt = f"""
Extract only named professional or academic projects explicitly written
in the resume.

Rules:
- Include only clearly named projects.
- Do not include employment responsibilities.
- Do not include education qualifications.
- Do not include certifications.
- Do not include skills.
- Do not invent project names.
- Keep each project as a separate list item.
- Return an empty list if no project is explicitly present.

Resume text:

{resume_text}
"""

    return _call_structured_llm(
        prompt=prompt,
        result_model=ProjectsResult,
        max_new_tokens=700,
    )


def extract_profile_with_llm(
    resume_text: str,
) -> ProfileResult:
    prompt = f"""
Extract only the candidate profile information explicitly written in the resume.

Rules:
- candidate_name must be the person's actual name.
- Do not use a company name as candidate_name.
- email must be an explicitly written email address.
- phone must be an explicitly written phone number.
- location must be the candidate's personal location, not a job location.
- Return null for placeholder locations such as City, State.
- professional_title must be an explicitly written professional title.
- Do not invent a professional title from job duties.
- summary must contain the explicitly written professional summary or objective.
- Do not create a summary when none is present.
- Do not include education, skills, projects, certifications, or experience.
- Return null for missing information.

Resume text:

{resume_text}
"""

    return _call_structured_llm(
        prompt=prompt,
        result_model=ProfileResult,
        max_new_tokens=900,
    )


def extract_languages_with_llm(
    resume_text: str,
) -> LanguagesResult:
    prompt = f"""
Extract only human languages explicitly written in the resume text.

Important rules:
- Return a language only when its exact name appears in the resume.
- Do not infer the language from the language used to write the resume.
- Do not invent languages.
- Do not copy words from these instructions into the result.
- Do not include programming languages, software, skills,
  certifications, education, or projects.
- If the resume does not explicitly mention any human language,
  return an empty list.

Resume text begins below:

--- RESUME START ---

{resume_text}

--- RESUME END ---
"""

    return _call_structured_llm(
        prompt=prompt,
        result_model=LanguagesResult,
        max_new_tokens=400,
    )


def parse_resume_with_focused_extractors(
    resume_text: str,
) -> ResumeData:
    profile_result = extract_profile_with_llm(resume_text)
    skills_result = extract_skills_with_llm(resume_text)
    education_result = extract_education_with_llm(resume_text)
    experience_result = extract_experience_with_llm(resume_text)
    certifications_result = extract_certifications_with_llm(resume_text)
    projects_result = extract_projects_with_llm(resume_text)
    languages_result = extract_languages_with_llm(resume_text)

    return ResumeData(
        candidate_name=profile_result.candidate_name,
        email=profile_result.email,
        phone=profile_result.phone,
        location=profile_result.location,
        professional_title=profile_result.professional_title,
        summary=profile_result.summary,
        skills=skills_result.skills,
        education=education_result.education,
        experience=experience_result.experience,
        certifications=certifications_result.certifications,
        projects=projects_result.projects,
        languages=languages_result.languages,
    )