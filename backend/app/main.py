from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError

from app import models  # noqa: F401
from app.database import Base, engine
from app.routes import auth_routes, brief_routes


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    try:
        Base.metadata.create_all(bind=engine)
    except SQLAlchemyError as exc:
        logger.exception("Database initialization failed.")
        raise RuntimeError(
            "Database connection failed. Check DATABASE_URL and Supabase network access."
        ) from exc
    yield


app = FastAPI(
    title="AI Account Brief Generator API",
    description="Generate authenticated GTM account briefs from pasted research notes.",
    version="0.2.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_routes.router)
app.include_router(brief_routes.router)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"status": "ok", "service": "AI Account Brief Generator API"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "backend"}
