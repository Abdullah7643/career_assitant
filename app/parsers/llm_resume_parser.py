from ollama import chat

from app.schemas.resume import ResumeData, SkillsResult, EducationResult, ExperienceResult, CertificationsResult, ProjectsResult, ProfileResult, LanguagesResult


MODEL_NAME = "gemma3:4b"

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

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        format=SkillsResult.model_json_schema(),
        options={
            "temperature": 0,
        },
    )

    return SkillsResult.model_validate_json(
        response.message.content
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

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        format=EducationResult.model_json_schema(),
        options={
            "temperature": 0,
        },
    )

    return EducationResult.model_validate_json(
        response.message.content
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
- A job title should be a short role name such as:
  "Support Specialist" or "Sales Associate/Cashier".
- If several role names appear within the same employment block,
  combine them into one job_title separated by " / ".
- company must contain the real employer name.
- Return null for placeholder employers such as:
  Company Name, CompanyName, Employer Name, or Organization Name.
- Return null for placeholder locations such as:
  City, State.
- Preserve the dates exactly as written in the resume.
- Preserve Current or Present as the end date.
- Do not invent missing information.
- Do not include education, projects, certifications, or skills.
- Do not repeat the job title inside responsibilities.
- Return an empty list when no employment history exists.

Example:

Input employment block:

Michael's Arts and Crafts Store
March 2017 - Current
Aid Store Manager, Assistant Store Manager,
Full-Time Replenishment Manager
Unload and stock merchandise.
Train new associates.

Correct output:

{{
  "job_title": "Aid Store Manager / Assistant Store Manager / Full-Time Replenishment Manager",
  "company": "Michael's Arts and Crafts Store",
  "start_date": "March 2017",
  "end_date": "Current",
  "responsibilities": [
    "Unload and stock merchandise",
    "Train new associates"
  ]
}}

Resume text:

{resume_text}
"""

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        format=ExperienceResult.model_json_schema(),
        options={
            "temperature": 0,
        },
    )

    return ExperienceResult.model_validate_json(
        response.message.content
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

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        format=CertificationsResult.model_json_schema(),
        options={
            "temperature": 0,
        },
    )

    return CertificationsResult.model_validate_json(
        response.message.content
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

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        format=ProjectsResult.model_json_schema(),
        options={
            "temperature": 0,
        },
    )

    return ProjectsResult.model_validate_json(
        response.message.content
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

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        format=ProfileResult.model_json_schema(),
        options={
            "temperature": 0,
        },
    )

    return ProfileResult.model_validate_json(
        response.message.content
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

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        format=LanguagesResult.model_json_schema(),
        options={
            "temperature": 0,
        },
    )

    return LanguagesResult.model_validate_json(
        response.message.content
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