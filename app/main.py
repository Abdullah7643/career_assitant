from fastapi import FastAPI
from app.api.routes.health import router as health_router
from app.api.routes.jobs import router as jobs_router
from app.api.routes.resumes import router as resume_router
from app.api.routes.recommendations import router as recommendations_router

app=FastAPI()

app.include_router(health_router)   
app.include_router(jobs_router)
app.include_router(resume_router)
app.include_router(recommendations_router)