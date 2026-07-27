from datetime import datetime
from sqlalchemy import BigInteger, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

class Job(Base):
    __tablename__="jobs"

    job_id: Mapped[int]= mapped_column(BigInteger, primary_key=True)
    job_title: Mapped[str]= mapped_column(String(255))
    company: Mapped[str| None]= mapped_column(String(255),nullable=True)
    descriptions:Mapped[str|None]=mapped_column(Text,nullable=True)
    location:Mapped[str|None]=mapped_column(String(255),nullable=True)
    category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    subcategory: Mapped[str | None] = mapped_column(String(255), nullable=True)
    role: Mapped[str | None] = mapped_column(String(255), nullable=True)
    employment_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    salary: Mapped[str | None] = mapped_column(String(255), nullable=True)
    listing_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)