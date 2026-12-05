from datetime import datetime
from typing import Any, Optional
from pydantic import BaseModel, Field


# --- Auth ---
class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str


class ProfileUpdateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    email_verified: bool
    account_status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Research ---
class ResearchCreateRequest(BaseModel):
    title: Optional[str] = Field(default=None, max_length=255)
    research_topic: str = Field(min_length=3, max_length=500)
    geography: str = Field(min_length=2, max_length=120)
    research_period: str = Field(min_length=2, max_length=120)
    research_questions: Optional[str] = Field(default=None, max_length=2000)
    research_depth: str = Field(default="Standard", pattern="^(Basic|Standard|Detailed)$")


class ResearchProjectResponse(BaseModel):
    id: int
    user_id: int
    title: Optional[str]
    research_topic: str
    geography: str
    research_period: str
    research_questions: Optional[str]
    research_depth: str
    status: str
    current_stage: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    updated_at: datetime
    sources_count: int = 0
    claims_count: int = 0
    verified_claims_count: int = 0
    has_report: bool = False

    model_config = {"from_attributes": True}


class ResearchTaskResponse(BaseModel):
    id: int
    agent_name: str
    execution_status: str
    error_message: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    output_data: Optional[str]

    model_config = {"from_attributes": True}


class SourceResponse(BaseModel):
    id: int
    project_id: int
    source_title: str
    publisher: Optional[str]
    source_url: str
    publication_date: Optional[str]
    retrieved_at: datetime
    source_content_reference: Optional[str]
    credibility_tier: Optional[str]

    model_config = {"from_attributes": True}


class ClaimResponse(BaseModel):
    id: int
    project_id: int
    claim_text: str
    numerical_value: Optional[str]
    unit: Optional[str]
    currency: Optional[str]
    geographic_scope: Optional[str]
    reporting_period: Optional[str]
    source_id: Optional[int]
    supporting_excerpt: Optional[str]
    verification_status: str
    verification_notes: Optional[str]
    extraction_timestamp: datetime
    source_title: Optional[str] = None
    source_url: Optional[str] = None
    publisher: Optional[str] = None
    publication_date: Optional[str] = None

    model_config = {"from_attributes": True}


# --- Reports ---
class ReportUpdateRequest(BaseModel):
    title: Optional[str] = None
    report_content: dict[str, Any]
    comments: Optional[str] = None


class ReportActionRequest(BaseModel):
    comments: Optional[str] = None


class ReviewHistoryResponse(BaseModel):
    id: int
    report_id: int
    reviewer_id: Optional[int]
    action: str
    comments: Optional[str]
    timestamp: datetime

    model_config = {"from_attributes": True}


class ReportResponse(BaseModel):
    id: int
    project_id: int
    user_id: int
    title: str
    report_content: dict[str, Any]
    version: int
    approval_status: str
    created_at: datetime
    approved_at: Optional[datetime]
    reviews: list[ReviewHistoryResponse] = []


# --- Admin ---
class AdminUserStatusRequest(BaseModel):
    account_status: str = Field(pattern="^(active|deactivated)$")
