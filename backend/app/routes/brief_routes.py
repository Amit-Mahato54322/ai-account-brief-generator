import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload

from app.ai_service import BriefGenerationError, generate_account_brief
from app.auth import get_current_user
from app.database import get_db
from app.models import Account, Brief, User
from app.schemas import BriefCreate, BriefResponse


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/briefs", tags=["briefs"])


@router.post("/generate", response_model=BriefResponse)
def generate_brief(
    payload: BriefCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    company_name = payload.company_name.strip()
    website = _clean_optional(payload.website)
    product_area = payload.product_area.strip()
    raw_notes = payload.raw_notes.strip()

    if not company_name:
        raise HTTPException(status_code=400, detail="Company name is required.")
    if not product_area:
        raise HTTPException(status_code=400, detail="Product area is required.")
    if not raw_notes:
        raise HTTPException(status_code=400, detail="Raw account notes are required.")

    account = Account(
        user_id=current_user.id,
        company_name=company_name,
        website=website,
        product_area=product_area,
    )

    try:
        db.add(account)
        db.flush()

        try:
            generated_sections = generate_account_brief(
                company_name=company_name,
                website=website,
                product_area=product_area,
                raw_notes=raw_notes,
            )
        except BriefGenerationError as exc:
            db.rollback()
            logger.exception("Brief generation failed.")
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        brief = Brief(
            account_id=account.id,
            user_id=current_user.id,
            raw_notes=raw_notes,
            company_summary=generated_sections.get("company_summary", ""),
            pain_points=generated_sections.get("pain_points", ""),
            discovery_questions=generated_sections.get("discovery_questions", ""),
            product_angle=generated_sections.get("product_angle", ""),
            follow_up_email=generated_sections.get("follow_up_email", ""),
        )
        db.add(brief)
        db.commit()
        db.refresh(account)
        db.refresh(brief)
    except HTTPException:
        raise
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail="Brief could not be saved.") from exc

    brief.account = account
    return _brief_to_response(brief)


@router.get("", response_model=list[BriefResponse])
def list_briefs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    try:
        briefs = (
            db.query(Brief)
            .options(joinedload(Brief.account))
            .filter(Brief.user_id == current_user.id)
            .order_by(Brief.created_at.desc(), Brief.id.desc())
            .all()
        )
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="Brief history could not be loaded.") from exc

    return [_brief_to_response(brief) for brief in briefs]


@router.get("/{brief_id}", response_model=BriefResponse)
def read_brief(
    brief_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    try:
        brief = (
            db.query(Brief)
            .options(joinedload(Brief.account))
            .filter(Brief.id == brief_id, Brief.user_id == current_user.id)
            .first()
        )
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=500, detail="Brief could not be loaded.") from exc

    if brief is None:
        raise HTTPException(status_code=404, detail="Brief not found.")

    return _brief_to_response(brief)


def _brief_to_response(brief: Brief) -> dict:
    account = brief.account
    return {
        "id": brief.id,
        "company_name": account.company_name,
        "website": account.website,
        "product_area": account.product_area,
        "raw_notes": brief.raw_notes,
        "company_summary": brief.company_summary or "",
        "pain_points": brief.pain_points or "",
        "discovery_questions": brief.discovery_questions or "",
        "product_angle": brief.product_angle or "",
        "follow_up_email": brief.follow_up_email or "",
        "created_at": brief.created_at,
    }


def _clean_optional(value: str | None) -> str | None:
    if value is None:
        return None
    cleaned = value.strip()
    return cleaned or None
