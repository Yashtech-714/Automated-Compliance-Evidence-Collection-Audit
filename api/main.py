"""
api/main.py
-----------
FastAPI application entry point.

Start with:
    uvicorn api.main:app --reload --port 8000

Frontend expects:  http://localhost:8000/api/...
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.routers import dashboard, requirements, evidence, frameworks, gaps, reports

app = FastAPI(
    title="Compliance Evidence API",
    description="Backend for the Compliance Evidence Management Platform",
    version="1.0.0",
)

# Allow the Vite dev server (port 5173) and any local origin during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:5174",
        "http://localhost:5175",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount all routers under /api prefix
app.include_router(dashboard.router, prefix="/api")
app.include_router(requirements.router, prefix="/api")
app.include_router(evidence.router, prefix="/api")
app.include_router(frameworks.router, prefix="/api")
app.include_router(gaps.router, prefix="/api")
app.include_router(reports.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "compliance-evidence-api"}


@app.get("/")
def root():
    return {"message": "Compliance Evidence API – visit /docs for Swagger UI"}
