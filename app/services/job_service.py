from app.repositories.job_repository import JobRepository

class JobService:

    def __init__(self, repository: JobRepository):
        self.repository=repository

    def get_all_jobs(self,limit:int=100):
        return self.repository.get_all(limit)
    
    def get_job_by_id(self, job_id: int):
        return self.repository.get_by_id(job_id)