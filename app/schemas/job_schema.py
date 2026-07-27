from datetime import datetime
from pydantic import BaseModel, ConfigDict

class JobResponse(BaseModel):
    job_id:int
    job_title:str
    company:str | None
    location: str | None
    category: str | None
    subcategory: str | None
    role: str | None
    employment_type: str | None
    salary: str | None
    listing_date: datetime | None

    # You may create this schema directly from a SQLAlchemy object
    model_config = ConfigDict(from_attributes=True)

class JobDetailResponse(BaseModel):
    job_id: int
    job_title: str
    company: str | None
    descriptions: str | None
    location: str | None
    category: str | None
    subcategory: str | None
    role: str | None
    employment_type: str | None
    salary: str | None
    listing_date: datetime | None

    model_config = ConfigDict(from_attributes=True)