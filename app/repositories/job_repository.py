from sqlalchemy.orm import Session
from app.models.job import Job
from sqlalchemy import select

class JobRepository:
    def __init__(self,db:Session):
        self.db=db

    def add(self,job:Job):
        self.db.add(job)

    def commit(self):
        self.db.commit()

    def rollback(self):
        self.db.rollback()

    def close(self):
        self.db.close()

    def get_all(self,limit:int=100)->list[Job]:
        statement= select(Job).limit(limit)
        result=self.db.execute(statement)
        return list(result.scalars().all())
    
    def get_by_id(self, job_id: int) -> Job | None:
        statement = select(Job).where(Job.job_id == job_id)

        result = self.db.execute(statement)

        return result.scalar_one_or_none()