from pydantic import BaseModel, Field

from datetime import datetime

from pydantic import ConfigDict



class EducationItem(BaseModel):
    degree: str | None = None
    field_of_study: str | None = None
    institution: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    description: str | None = None


class EducationResult(BaseModel):
    education: list[EducationItem] = Field(default_factory=list)


class ExperienceItem(BaseModel):
    job_title: str | None = None
    company: str | None = None
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    responsibilities: list[str] = Field(default_factory=list)


class ExperienceResult(BaseModel):
    experience: list[ExperienceItem] = Field(default_factory=list)

class CertificationsResult(BaseModel):
    certifications: list[str] = Field(default_factory=list)

class ProjectsResult(BaseModel):
    projects: list[str] = Field(default_factory=list)

class ProfileResult(BaseModel):
    candidate_name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    professional_title: str | None = None
    summary: str | None = None

class LanguagesResult(BaseModel):
    languages: list[str] = Field(default_factory=list)


class ResumeData(BaseModel):
    candidate_name: str | None = Field(
        default=None,
        description="Candidate's actual name; never infer it.",
    )
    email: str | None = Field(
        default=None,
        description="Candidate's explicitly stated email address.",
    )
    phone: str | None = Field(
        default=None,
        description="Candidate's explicitly stated phone number.",
    )
    location: str | None = Field(
        default=None,
        description="Candidate's actual location, not a placeholder.",
    )
    professional_title: str | None = Field(
        default=None,
        description=(
            "Candidate's profession or primary occupational title, "
            "not an employer name."
        ),
    )
    summary: str | None = Field(
        default=None,
        description="Candidate's professional summary when explicitly present.",
    )
    skills: list[str] = Field(
        default_factory=list,
        description=(
            "Professional skills only. Do not include certifications, "
            "languages, degrees or general sentences."
        ),
    )
    education: list[EducationItem] = Field(
        default_factory=list,
        description="All education and academic qualifications.",
    )
    experience: list[ExperienceItem] = Field(
        default_factory=list,
        description="All employment positions.",
    )
    certifications: list[str] = Field(
        default_factory=list,
        description=(
            "Certifications, licences and formal professional training only."
        ),
    )
    projects: list[str] = Field(
        default_factory=list,
        description="Named professional or academic projects.",
    )
    languages: list[str] = Field(
        default_factory=list,
        description=(
            "Human languages explicitly listed in the resume. "
            "Never infer a language from the resume's writing."
        ),
    )

class SkillsResult(BaseModel):
    skills: list[str] = Field(default_factory=list)


class ResumeResponse(ResumeData):
    resume_id: int
    filename: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)