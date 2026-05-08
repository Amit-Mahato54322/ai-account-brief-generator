from pydantic import BaseModel
from .ai_service import generate_account_brief
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.ai_service import generate_account_brief, generate_mock_brief
from app.database import create_account, create_brief, get_all_briefs, get_brief_by_id, init_db
from app.schemas import BriefRequest, BriefResponse

class BriefRequest(BaseModel):
    company_name: str
    website: str = ""
    product_area: str
    raw_notes: str


@app.post("/generate-brief")
def generate_brief(request: BriefRequest):
    brief = generate_account_brief(
        company_name=request.company_name,
        website=request.website,
        product_area=request.product_area,
        raw_notes=request.raw_notes,
    )

    return {
        "company_name": request.company_name,
        "website": request.website,
        "product_area": request.product_area,
        **brief,
    }

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(
    title="AI Account Brief Generator API",
    description="Generate structured GTM account briefs from pasted research notes.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root() -> dict[str, str]:
    return {"status": "ok", "service": "AI Account Brief Generator API"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "backend"}


@app.post("/generate-brief", response_model=BriefResponse)
def generate_brief(request: BriefRequest) -> dict:
    company_name = request.company_name.strip()
    raw_notes = request.raw_notes.strip()
    website = _clean_optional(request.website)
    product_area = _clean_optional(request.product_area)

    if not company_name:
        raise HTTPException(status_code=400, detail="Company name is required.")
    if not raw_notes:
        raise HTTPException(status_code=400, detail="Raw account notes are required.")

    account_id = create_account(company_name, website, product_area)
    try:
        generated_sections = generate_account_brief(company_name, website, product_area, raw_notes)
    except Exception:
        logger.warning("Brief generation failed; falling back to mock generator.")
        generated_sections = generate_mock_brief(company_name, website, product_area, raw_notes)

    saved_brief = create_brief(account_id, raw_notes, generated_sections)
    if not saved_brief:
        raise HTTPException(status_code=500, detail="Brief could not be saved.")
    return saved_brief


@app.get("/briefs", response_model=list[BriefResponse])
def list_briefs() -> list[dict]:
    return get_all_briefs()


@app.get("/briefs/{brief_id}", response_model=BriefResponse)
def read_brief(brief_id: int) -> dict:
    saved_brief = get_brief_by_id(brief_id)
    if not saved_brief:
        raise HTTPException(status_code=404, detail="Brief not found.")
    return saved_brief


def _clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None
