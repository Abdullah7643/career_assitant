from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models.resume import Resume


class ResumeRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, resume: Resume) -> None:
        self.db.add(resume)

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()

    def refresh(self, resume: Resume) -> None:
        self.db.refresh(resume)

    def get_by_id(self,resume_id: int,) -> Resume | None:
        return self.db.get(Resume, resume_id)
    
    def get_all(self,limit: int = 100,) -> list[Resume]:
        statement = (select(Resume).order_by(Resume.resume_id.desc()).limit(limit))
        result = self.db.execute(statement)
        return list(result.scalars().all())