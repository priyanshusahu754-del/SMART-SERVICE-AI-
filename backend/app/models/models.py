from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(180), unique=True, nullable=False, index=True)
    role = Column(String(80), nullable=False, default="Customer Service Manager")
    department = Column(String(100), nullable=True)
    avatar_initials = Column(String(8), nullable=False, default="SM")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    sla_hours = Column(Integer, nullable=False, default=24)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CustomerQuery(Base):
    __tablename__ = "customer_queries"

    id = Column(Integer, primary_key=True, index=True)
    query_code = Column(String(32), unique=True, nullable=False, index=True)
    query_text = Column(Text, nullable=False)
    customer_id = Column(String(80), nullable=True, index=True)
    department_hint = Column(String(100), nullable=True)
    source = Column(String(40), nullable=False, default="Website", index=True)
    response_style = Column(String(40), nullable=False, default="Professional")
    is_demo = Column(Boolean, nullable=False, default=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    analysis = relationship(
        "QueryAnalysis",
        back_populates="query",
        uselist=False,
        cascade="all, delete-orphan",
    )
    escalation = relationship(
        "EscalationCase",
        back_populates="query",
        uselist=False,
        cascade="all, delete-orphan",
    )


class QueryAnalysis(Base):
    __tablename__ = "query_analyses"

    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(
        Integer,
        ForeignKey("customer_queries.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    category = Column(String(80), nullable=False, index=True)
    intent = Column(String(160), nullable=False)
    sentiment = Column(String(40), nullable=False, index=True)
    priority = Column(String(40), nullable=False, index=True)
    complexity = Column(String(40), nullable=False)
    confidence = Column(Float, nullable=False)
    recommended_solution = Column(String(60), nullable=False, index=True)
    explanation = Column(Text, nullable=False)
    automation_suitability = Column(String(40), nullable=False)
    escalation_required = Column(Boolean, nullable=False, default=False, index=True)
    escalation_reason = Column(Text, nullable=True)
    recommended_department = Column(String(100), nullable=False)
    workflow = Column(Text, nullable=True)
    trigger_condition = Column(Text, nullable=True)
    expected_action = Column(Text, nullable=True)
    customer_response = Column(Text, nullable=False)
    analysis_method = Column(String(40), nullable=False, default="Rule-Based Fallback")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)

    query = relationship("CustomerQuery", back_populates="analysis")


class EscalationCase(Base):
    __tablename__ = "escalation_cases"

    id = Column(Integer, primary_key=True, index=True)
    case_code = Column(String(32), unique=True, nullable=False, index=True)
    query_id = Column(
        Integer,
        ForeignKey("customer_queries.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
    )
    escalation_reason = Column(Text, nullable=False)
    priority = Column(String(40), nullable=False, index=True)
    assigned_department = Column(String(100), nullable=False, index=True)
    status = Column(String(40), nullable=False, default="Pending", index=True)
    suggested_employee_action = Column(Text, nullable=True)
    is_demo = Column(Boolean, nullable=False, default=False, index=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    query = relationship("CustomerQuery", back_populates="escalation")
    notes = relationship(
        "InternalNote",
        back_populates="escalation_case",
        cascade="all, delete-orphan",
        order_by="InternalNote.created_at.desc()",
    )


class InternalNote(Base):
    __tablename__ = "internal_notes"

    id = Column(Integer, primary_key=True, index=True)
    escalation_id = Column(
        Integer,
        ForeignKey("escalation_cases.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    author_name = Column(String(120), nullable=False, default="Customer Service Manager")
    note_text = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    escalation_case = relationship("EscalationCase", back_populates="notes")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(60), nullable=False, index=True)
    entity_id = Column(String(60), nullable=False, index=True)
    action = Column(String(80), nullable=False)
    details = Column(Text, nullable=True)
    actor = Column(String(120), nullable=False, default="System")
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False, index=True)


class AISetting(Base):
    __tablename__ = "ai_settings"

    id = Column(Integer, primary_key=True, index=True)
    ai_provider = Column(String(60), nullable=False, default="gemini")
    ai_model = Column(String(80), nullable=False, default="gemini-2.5-flash")
    confidence_threshold = Column(Float, nullable=False, default=0.72)
    escalation_sensitivity = Column(String(40), nullable=False, default="Balanced")
    auto_escalate_negative_high = Column(Boolean, nullable=False, default=True)
    default_response_style = Column(String(40), nullable=False, default="Professional")
    estimated_minutes_saved_per_auto = Column(Float, nullable=False, default=6.0)
    hourly_support_cost_usd = Column(Float, nullable=False, default=28.0)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class Scenario(Base):
    __tablename__ = "scenarios"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(160), nullable=False)
    industry = Column(String(80), nullable=False, index=True)
    query_text = Column(Text, nullable=False)
    source = Column(String(40), nullable=False, default="Website")
    expected_category = Column(String(80), nullable=False)
    expected_solution = Column(String(60), nullable=False)
    expected_priority = Column(String(40), nullable=False)
    description = Column(Text, nullable=False)
