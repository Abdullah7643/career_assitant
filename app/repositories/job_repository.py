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

    def get_by_id(
        self,
        job_id: int,
    ) -> Job | None:
        return self.db.get(Job, job_id)
    
    def get_by_ids(
        self,
        job_ids: list[int],
    ) -> list[Job]:
        if not job_ids:
            return []

        statement = select(Job).where(
            Job.job_id.in_(job_ids)
        )

        result = self.db.execute(statement)

        jobs = list(result.scalars().all())

        jobs_by_id = {
            job.job_id: job
            for job in jobs
        }

        return [
            jobs_by_id[job_id]
            for job_id in job_ids
            if job_id in jobs_by_id
        ]