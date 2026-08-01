from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.api.routes.interviews import (
    router as interviews_router,
)
from app.api.routes.jobs import router as jobs_router
from app.api.routes.match_analysis import (
    router as match_analysis_router,
)
from app.api.routes.recommendations import (
    router as recommendations_router,
)
from app.api.routes.resume_improvements import (
    router as resume_improvements_router,
)
from app.api.routes.assistant import (
    router as assistant_router,
)
from app.api.routes.resumes import router as resume_router


app = FastAPI()


app.include_router(health_router)
app.include_router(jobs_router)
app.include_router(resume_router)
app.include_router(recommendations_router)
app.include_router(match_analysis_router)
app.include_router(interviews_router)
app.include_router(resume_improvements_router)
app.include_router(assistant_router)