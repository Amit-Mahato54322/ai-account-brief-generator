from pydantic import BaseModel, Field


class BriefRequest(BaseModel):
    company_name: str = Field(..., min_length=1)
    website: str | None = None
    product_area: str | None = None
    raw_notes: str = Field(..., min_length=1)


class BriefSummary(BaseModel):
    company_summary: str
    pain_points: str
    discovery_questions: str
    product_angle: str
    follow_up_email: str


class BriefResponse(BaseModel):
    id: int
    account_id: int
    company_name: str
    website: str | None = None
    product_area: str | None = None
    raw_notes: str
    generated_sections: BriefSummary
    created_at: str
