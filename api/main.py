"""
NourishNet API. Run from the repository root:

    uvicorn api.main:app --reload --port 8000

OpenAPI docs at /docs. See docs/api_reference.md.
"""

import logging
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.config import REPO_ROOT, settings
from api.db import Base, SessionLocal, engine
from api.routers import auth, donations, pipeline, shipments, sites

# The research code opens data/ and results/ with paths relative to the repo root.
os.chdir(REPO_ROOT)
log = logging.getLogger("nourishnet.api")



@asynccontextmanager
async def lifespan(_app: FastAPI):
    if not settings.jwt_secret_from_env:
        log.warning("JWT_SECRET not set: using a random per-process secret (dev only).")
    if settings.create_tables_on_start:
        Base.metadata.create_all(engine)
    if settings.seed_on_start:
        from api.seed import seed
        with SessionLocal() as db:
            seed(db)
    yield


app = FastAPI(lifespan=lifespan, title="NourishNet API", version="1.0.0",
              description="HTTP API around the NourishNet research pipeline "
                          "(Stage 1 prediction, PAPS 2.0 allocation, PA-VRP routing, verification).")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])

for r in (auth.router, pipeline.router, sites.router, donations.router, shipments.router):
    app.include_router(r)

STARTED = time.time()


@app.get("/health", tags=["meta"])
def health():
    from sqlalchemy import text
    with SessionLocal() as db:
        db.execute(text("SELECT 1"))
    return {"status": "ok", "database": engine.url.get_backend_name(),
            "uptime_seconds": round(time.time() - STARTED, 1)}
