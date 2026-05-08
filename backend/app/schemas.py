from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class UserResponse(BaseModel):
    id: int
    email: EmailStr

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


class BriefCreate(BaseModel):
    company_name: str = Field(..., min_length=1)
    website: str | None = None
    product_area: str = Field(..., min_length=1)
    raw_notes: str = Field(..., min_length=1)


class BriefSummary(BaseModel):
    company_summary: str
    pain_points: str
    discovery_questions: str
    product_angle: str
    follow_up_email: str


class BriefResponse(BaseModel):
    id: int
    company_name: str
    website: str | None = None
    product_area: str
    raw_notes: str
    company_summary: str
    pain_points: str
    discovery_questions: str
    product_angle: str
    follow_up_email: str
    created_at: datetime

    class Config:
        from_attributes = True
