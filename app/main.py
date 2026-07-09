from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.database import Base, engine
from app.middleware.rate_limit import rate_limit_middleware
from app.routers import audit_logs, auth, briefs, reviews, submissions
from app.models import *  # noqa: F401,F403

settings = get_settings()
app = FastAPI(title="ta-assessment-api", version="0.1.0")


@app.middleware("http")
async def apply_rate_limit(request: Request, call_next):
    return await rate_limit_middleware(request, call_next)


@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(auth.router)
app.include_router(briefs.router)
app.include_router(submissions.router)
app.include_router(reviews.router)
app.include_router(audit_logs.router)
