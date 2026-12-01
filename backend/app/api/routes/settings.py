from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.session import get_db
from app.models.models import AISetting, Department, User
from app.schemas.schemas import (
    DepartmentCreate,
    DepartmentSchema,
    SettingsResponse,
    SettingsUpdateRequest,
)

router = APIRouter(prefix="/settings", tags=["Settings"])


def _build_settings_response(db: Session) -> SettingsResponse:
    app_cfg = get_settings()
    ai_cfg = db.query(AISetting).first()
    if not ai_cfg:
        ai_cfg = AISetting()
        db.add(ai_cfg)
        db.commit()
        db.refresh(ai_cfg)

    user = db.query(User).first()
    if not user:
        user = User(
            name="Sarah Mitchell",
            email="sarah.mitchell@smartservice.ai",
            role="Customer Service Manager",
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    departments = db.query(Department).order_by(Department.name.asc()).all()

    return SettingsResponse(
        ai_provider=ai_cfg.ai_provider,
        ai_model=ai_cfg.ai_model,
        ai_key_configured=app_cfg.has_ai_key,
        confidence_threshold=ai_cfg.confidence_threshold,
        escalation_sensitivity=ai_cfg.escalation_sensitivity,
        auto_escalate_negative_high=ai_cfg.auto_escalate_negative_high,
        default_response_style=ai_cfg.default_response_style,
        estimated_minutes_saved_per_auto=ai_cfg.estimated_minutes_saved_per_auto,
        hourly_support_cost_usd=ai_cfg.hourly_support_cost_usd,
        user_name=user.name,
        user_email=user.email,
        user_role=user.role,
        departments=[
            DepartmentSchema(
                id=d.id,
                name=d.name,
                description=d.description,
                sla_hours=d.sla_hours,
                is_active=d.is_active,
            )
            for d in departments
        ],
    )


@router.get("", response_model=SettingsResponse)
def get_application_settings(db: Session = Depends(get_db)):
    """Retrieve AI configuration, business thresholds, user profile, and departments (never exposing API keys)."""
    return _build_settings_response(db)


@router.patch("", response_model=SettingsResponse)
def update_application_settings(payload: SettingsUpdateRequest, db: Session = Depends(get_db)):
    """Update AI threshold, escalation sensitivity, preferences, and manager profile."""
    ai_cfg = db.query(AISetting).first()
    if not ai_cfg:
        ai_cfg = AISetting()
        db.add(ai_cfg)

    if payload.ai_provider is not None:
        ai_cfg.ai_provider = payload.ai_provider
    if payload.ai_model is not None:
        ai_cfg.ai_model = payload.ai_model
    if payload.confidence_threshold is not None:
        ai_cfg.confidence_threshold = payload.confidence_threshold
    if payload.escalation_sensitivity is not None:
        ai_cfg.escalation_sensitivity = payload.escalation_sensitivity
    if payload.auto_escalate_negative_high is not None:
        ai_cfg.auto_escalate_negative_high = payload.auto_escalate_negative_high
    if payload.default_response_style is not None:
        ai_cfg.default_response_style = payload.default_response_style
    if payload.estimated_minutes_saved_per_auto is not None:
        ai_cfg.estimated_minutes_saved_per_auto = payload.estimated_minutes_saved_per_auto
    if payload.hourly_support_cost_usd is not None:
        ai_cfg.hourly_support_cost_usd = payload.hourly_support_cost_usd

    user = db.query(User).first()
    if user:
        if payload.user_name is not None:
            user.name = payload.user_name
            parts = payload.user_name.strip().split()
            user.avatar_initials = "".join(p[0].upper() for p in parts[:2]) or "SM"
        if payload.user_email is not None:
            user.email = payload.user_email
        if payload.user_role is not None:
            user.role = payload.user_role

    db.commit()
    return _build_settings_response(db)


@router.post("/departments", response_model=DepartmentSchema, status_code=status.HTTP_201_CREATED)
def create_department(payload: DepartmentCreate, db: Session = Depends(get_db)):
    """Add a new support department for escalation routing."""
    existing = db.query(Department).filter(Department.name == payload.name.strip()).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Department already exists")

    dept = Department(
        name=payload.name.strip(),
        description=payload.description,
        sla_hours=payload.sla_hours,
        is_active=True,
    )
    db.add(dept)
    db.commit()
    db.refresh(dept)
    return DepartmentSchema(
        id=dept.id,
        name=dept.name,
        description=dept.description,
        sla_hours=dept.sla_hours,
        is_active=dept.is_active,
    )
