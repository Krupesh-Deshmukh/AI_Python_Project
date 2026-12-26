"""TalentLens AI — FastAPI application entry point.

Serves both the modular REST API (`/api/v1/*`) and the responsive frontend
from a single local command:
    uvicorn app.main:app --reload
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config.settings import settings
from app.routes import analysis, history, meta

app = FastAPI(
    title=f"{settings.app_name} API",
    version=settings.app_version,
    description=(
        "Production-grade Python NLP & Machine Learning API for resume parsing, "
        "career-track classification (TF-IDF + Logistic Regression), cosine similarity "
        "Job Description matching, skill-gap intelligence, and explainable ATS scoring."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS for local development and split Firebase Hosting <-> Render deployments
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers BEFORE static file catch-all mount
app.include_router(meta.router)
app.include_router(analysis.router)
app.include_router(history.router)

# Serve frontend static files so root-relative paths (css/, js/, assets/) work
# identically both locally on FastAPI and on Firebase Hosting.
if settings.frontend_dir.exists():
    app.mount(
        "/static",
        StaticFiles(directory=str(settings.frontend_dir)),
        name="static",
    )
    app.mount(
        "/",
        StaticFiles(directory=str(settings.frontend_dir), html=True),
        name="frontend",
    )
else:
    @app.get("/", include_in_schema=False)
    async def api_root() -> dict[str, str]:
        return {
            "app": settings.app_name,
            "status": "running",
            "docs": "/docs",
        }
