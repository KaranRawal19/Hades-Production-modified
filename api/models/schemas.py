from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from api.models.orm import UserRole, OrgPlan, Visibility, RunStatus
from pydantic import BaseModel, EmailStr, Field
from typing import Literal

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    display_name: str
    org_name: str
    org_slug: str
    # Enforce valid role selections at the validation layer
    requested_role: Literal["admin", "power_user", "user"] = Field(default="user")

# ── Auth ─────────────────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    display_name: str
    org_name: str
    org_slug: str
    requested_role: Literal["admin", "power_user", "user"] = Field(default="user")
class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RefreshRequest(BaseModel):
    refresh_token: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: str
    email: str
    display_name: str
    role: UserRole
    org_id: Optional[str]
    is_power_user: bool
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Problems ──────────────────────────────────────────────────────────────────

class ProblemCreate(BaseModel):
    title: str
    visibility: Visibility = Visibility.private

class ProblemUpdate(BaseModel):
    title: Optional[str] = None
    visibility: Optional[Visibility] = None

class ProblemOut(BaseModel):
    id: str
    owner_id: str
    org_id: Optional[str]
    title: str
    visibility: Visibility
    created_at: datetime
    run_count: int = 0
    model_config = {"from_attributes": True}


# ── Runs ──────────────────────────────────────────────────────────────────────

class RunCreate(BaseModel):
    problem_text: str

class RunOut(BaseModel):
    id: str
    problem_id: str
    triggered_by: str
    version: int
    problem_text: str
    status: RunStatus
    final_decision: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]
    model_config = {"from_attributes": True}

class AgentOutputOut(BaseModel):
    id: str
    run_id: str
    agent_name: str
    raw_output: str
    latency_ms: int
    tokens_used: Optional[int]
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Feedback ──────────────────────────────────────────────────────────────────

class FeedbackCreate(BaseModel):
    chosen_agent: Optional[str] = None
    rating: Optional[int] = None
    notes: Optional[str] = None

    @field_validator("rating")
    @classmethod
    def rating_range(cls, v):
        if v is not None and not (1 <= v <= 5):
            raise ValueError("Rating must be between 1 and 5")
        return v

class FeedbackOut(BaseModel):
    id: str
    run_id: str
    user_id: str
    chosen_agent: Optional[str]
    rating: Optional[int]
    notes: Optional[str]
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Comments ──────────────────────────────────────────────────────────────────

class CommentCreate(BaseModel):
    body: str
    parent_id: Optional[str] = None

class CommentUpdate(BaseModel):
    body: str

class CommentOut(BaseModel):
    id: str
    run_id: str
    user_id: str
    parent_id: Optional[str]
    body: str
    created_at: datetime
    edited_at: Optional[datetime]
    model_config = {"from_attributes": True}


# ── Sharing ───────────────────────────────────────────────────────────────────

class ShareCreate(BaseModel):
    is_public_link: bool = False
    expires_at: Optional[datetime] = None

class ShareOut(BaseModel):
    id: str
    run_id: str
    share_token: str
    is_public_link: bool
    expires_at: Optional[datetime]
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Analytics ─────────────────────────────────────────────────────────────────

class PersonalAnalyticsOut(BaseModel):
    total_runs: int
    avg_rating_given: Optional[float]
    most_trusted_agent: Optional[str]
    runs_this_month: int

class OrgAnalyticsOut(BaseModel):
    total_runs: int
    active_users: int
    most_trusted_agent: Optional[str]
    avg_rating: Optional[float]

class AgentTrustOut(BaseModel):
    agent_name: str
    period: str
    times_chosen: int
    total_runs: int
    trust_rate: Optional[float]
    avg_rating: Optional[float]


# ── Admin ────────────────────────────────────────────────────────────────────

class UserAdminUpdate(BaseModel):
    role: Optional[UserRole] = None
    is_power_user: Optional[bool] = None
    org_id: Optional[str] = None

class OrgAdminUpdate(BaseModel):
    name: Optional[str] = None
    plan: Optional[OrgPlan] = None

class OrgOut(BaseModel):
    id: str
    name: str
    slug: str
    plan: OrgPlan
    created_at: datetime
    model_config = {"from_attributes": True}

class AgentConfigCreate(BaseModel):
    agent_name: str
    model: str
    system_prompt: str
    temperature: float = 0.7
    max_tokens: int = 500

class AgentConfigOut(BaseModel):
    id: str
    agent_name: str
    org_id: Optional[str]
    model: str
    system_prompt: str
    temperature: float
    max_tokens: int
    is_active: bool
    version: int
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Pagination wrapper ────────────────────────────────────────────────────────

class Page(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    has_next: bool


# ── Agent 1:1 Chat ────────────────────────────────────────────────────────────

class ChatMessageCreate(BaseModel):
    content: str

class ChatMessageOut(BaseModel):
    id: str
    run_id: str
    user_id: str
    agent_name: str
    role: str  # "user" | "assistant"
    content: str
    created_at: datetime
    model_config = {"from_attributes": True}
