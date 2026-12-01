from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.api.serializers import serialize_escalation_case
from app.database.session import get_db
from app.models.models import ActivityLog, CustomerQuery, EscalationCase, InternalNote
from app.schemas.schemas import (
    EscalationCaseResponse,
    EscalationUpdateRequest,
    InternalNoteCreate,
    InternalNoteResponse,
)

router = APIRouter(prefix="/escalations", tags=["Escalations"])


def _get_history(db: Session, case_code: str) -> list:
    return (
        db.query(ActivityLog)
        .filter(ActivityLog.entity_type == "escalation", ActivityLog.entity_id == case_code)
        .order_by(ActivityLog.created_at.desc())
        .all()
    )


@router.get("", response_model=List[EscalationCaseResponse])
def list_escalations(
    priority: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    department: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List all escalation cases requiring human intervention."""
    q = (
        db.query(EscalationCase)
        .join(CustomerQuery)
        .options(
            joinedload(EscalationCase.query).joinedload(CustomerQuery.analysis),
            joinedload(EscalationCase.notes),
        )
    )

    if priority:
        q = q.filter(EscalationCase.priority == priority)
    if status_filter:
        q = q.filter(EscalationCase.status == status_filter)
    if department:
        q = q.filter(EscalationCase.assigned_department == department)
    if search:
        like = f"%{search.strip()}%"
        q = q.filter(
            (EscalationCase.case_code.ilike(like))
            | (EscalationCase.escalation_reason.ilike(like))
            | (CustomerQuery.query_text.ilike(like))
        )

    cases = q.order_by(EscalationCase.created_at.desc()).all()
    return [serialize_escalation_case(c, _get_history(db, c.case_code)) for c in cases]


@router.patch("/{escalation_id}", response_model=EscalationCaseResponse)
def update_escalation(
    escalation_id: int,
    payload: EscalationUpdateRequest,
    db: Session = Depends(get_db),
):
    """Update escalation status, assigned department, or priority."""
    esc = (
        db.query(EscalationCase)
        .options(
            joinedload(EscalationCase.query).joinedload(CustomerQuery.analysis),
            joinedload(EscalationCase.notes),
        )
        .filter(EscalationCase.id == escalation_id)
        .first()
    )
    if not esc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Escalation case not found")

    changes = []
    if payload.status and payload.status != esc.status:
        changes.append(f"Status: {esc.status} -> {payload.status}")
        esc.status = payload.status
    if payload.assigned_department and payload.assigned_department != esc.assigned_department:
        changes.append(f"Department: {esc.assigned_department} -> {payload.assigned_department}")
        esc.assigned_department = payload.assigned_department
    if payload.priority and payload.priority != esc.priority:
        changes.append(f"Priority: {esc.priority} -> {payload.priority}")
        esc.priority = payload.priority

    if changes:
        db.add(
            ActivityLog(
                entity_type="escalation",
                entity_id=esc.case_code,
                action="Escalation Updated",
                details="; ".join(changes),
                actor="Customer Service Manager",
            )
        )
        db.commit()
        db.refresh(esc)

    return serialize_escalation_case(esc, _get_history(db, esc.case_code))


@router.post("/{escalation_id}/notes", response_model=InternalNoteResponse, status_code=status.HTTP_201_CREATED)
def add_internal_note(
    escalation_id: int,
    payload: InternalNoteCreate,
    db: Session = Depends(get_db),
):
    """Add an internal manager/agent note to an escalation case."""
    esc = db.query(EscalationCase).filter(EscalationCase.id == escalation_id).first()
    if not esc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Escalation case not found")

    note = InternalNote(
        escalation_id=esc.id,
        author_name=payload.author_name.strip(),
        note_text=payload.note_text.strip(),
    )
    db.add(note)
    db.add(
        ActivityLog(
            entity_type="escalation",
            entity_id=esc.case_code,
            action="Internal Note Added",
            details=f"Note by {note.author_name}",
            actor=note.author_name,
        )
    )
    db.commit()
    db.refresh(note)
    return InternalNoteResponse(
        id=note.id,
        author_name=note.author_name,
        note_text=note.note_text,
        created_at=note.created_at,
    )
