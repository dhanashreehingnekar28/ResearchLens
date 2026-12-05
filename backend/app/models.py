from datetime import datetime, timezone
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
)
from sqlalchemy.orm import relationship
from app.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(32), nullable=False, default="researcher")  # researcher | admin
    email_verified = Column(Boolean, default=False, nullable=False)
    account_status = Column(String(32), default="active", nullable=False)  # active | deactivated
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    projects = relationship("ResearchProject", back_populates="owner", cascade="all, delete-orphan")
    reports = relationship("GeneratedReport", back_populates="author")
    auth_tokens = relationship("AuthToken", back_populates="user", cascade="all, delete-orphan")


class AuthToken(Base):
    __tablename__ = "auth_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String(255), nullable=False, index=True)
    token_type = Column(String(32), nullable=False)  # email_verify | password_reset
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    user = relationship("User", back_populates="auth_tokens")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action = Column(String(100), nullable=False)
    details = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class ResearchProject(Base):
    __tablename__ = "research_projects"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=True)
    research_topic = Column(String(500), nullable=False)
    geography = Column(String(120), nullable=False)
    research_period = Column(String(120), nullable=False)
    research_questions = Column(Text, nullable=True)
    research_depth = Column(String(32), nullable=False, default="Standard")  # Basic | Standard | Detailed
    status = Column(String(48), nullable=False, default="pending")
    # pending | planning | searching | extracting | verifying | analyzing | generating | awaiting_approval | completed | failed
    current_stage = Column(String(120), nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    owner = relationship("User", back_populates="projects")
    tasks = relationship("ResearchTask", back_populates="project", cascade="all, delete-orphan")
    sources = relationship("Source", back_populates="project", cascade="all, delete-orphan")
    claims = relationship("ResearchClaim", back_populates="project", cascade="all, delete-orphan")
    reports = relationship("GeneratedReport", back_populates="project", cascade="all, delete-orphan")


class ResearchTask(Base):
    __tablename__ = "research_tasks"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_name = Column(String(64), nullable=False)
    input_data = Column(Text, nullable=True)
    output_data = Column(Text, nullable=True)
    execution_status = Column(String(32), nullable=False, default="pending")  # pending | running | completed | failed
    error_message = Column(Text, nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    project = relationship("ResearchProject", back_populates="tasks")


class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    source_title = Column(String(500), nullable=False)
    publisher = Column(String(255), nullable=True)
    source_url = Column(String(1000), nullable=False)
    publication_date = Column(String(64), nullable=True)
    retrieved_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    source_content_reference = Column(Text, nullable=True)
    credibility_tier = Column(String(64), nullable=True)

    project = relationship("ResearchProject", back_populates="sources")
    claims = relationship("ResearchClaim", back_populates="source")


class ResearchClaim(Base):
    __tablename__ = "research_claims"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    claim_text = Column(Text, nullable=False)
    numerical_value = Column(String(120), nullable=True)
    unit = Column(String(64), nullable=True)
    currency = Column(String(32), nullable=True)
    geographic_scope = Column(String(120), nullable=True)
    reporting_period = Column(String(120), nullable=True)
    source_id = Column(Integer, ForeignKey("sources.id", ondelete="SET NULL"), nullable=True, index=True)
    supporting_excerpt = Column(Text, nullable=True)
    verification_status = Column(String(32), nullable=False, default="Unverified")
    # Verified | Needs Review | Conflicting | Unverified
    verification_notes = Column(Text, nullable=True)
    extraction_timestamp = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    project = relationship("ResearchProject", back_populates="claims")
    source = relationship("Source", back_populates="claims")


class GeneratedReport(Base):
    __tablename__ = "generated_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(500), nullable=False)
    report_content = Column(Text, nullable=False)
    version = Column(Integer, nullable=False, default=1)
    approval_status = Column(String(32), nullable=False, default="pending_review")
    # pending_review | approved | rejected
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    approved_at = Column(DateTime(timezone=True), nullable=True)

    project = relationship("ResearchProject", back_populates="reports")
    author = relationship("User", back_populates="reports")
    reviews = relationship("ReviewHistory", back_populates="report", cascade="all, delete-orphan")


class ReviewHistory(Base):
    __tablename__ = "review_history"

    id = Column(Integer, primary_key=True, index=True)
    report_id = Column(Integer, ForeignKey("generated_reports.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = Column(String(32), nullable=False)  # edited | approved | rejected
    comments = Column(Text, nullable=True)
    timestamp = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    report = relationship("GeneratedReport", back_populates="reviews")


Index("ix_research_projects_user_status", ResearchProject.user_id, ResearchProject.status)
