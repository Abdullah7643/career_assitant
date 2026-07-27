from datetime import datetime

from sqlalchemy import DateTime, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Resume(Base):
    __tablename__ = "resumes"

    resume_id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True,)

    filename: Mapped[str] = mapped_column(String(255),nullable=False,)

    candidate_name: Mapped[str | None] = mapped_column(String(255),nullable=True,)

    email: Mapped[str | None] = mapped_column(String(255),nullable=True,)

    phone: Mapped[str | None] = mapped_column(String(50),nullable=True,)

    location: Mapped[str | None] = mapped_column(String(255),nullable=True,)

    professional_title: Mapped[str | None] = mapped_column(String(255),nullable=True,)

    summary: Mapped[str | None] = mapped_column(Text,nullable=True,)

    skills: Mapped[list] = mapped_column(JSON,nullable=False,default=list,)

    education: Mapped[list] = mapped_column(JSON,nullable=False,default=list,)

    experience: Mapped[list] = mapped_column(JSON,nullable=False,default=list,)

    certifications: Mapped[list] = mapped_column(JSON,nullable=False,default=list,)

    projects: Mapped[list] = mapped_column(JSON,nullable=False,default=list,)

    languages: Mapped[list] = mapped_column(JSON,nullable=False,default=list,)

    created_at: Mapped[datetime] = mapped_column(DateTime,default=datetime.utcnow,nullable=False,)