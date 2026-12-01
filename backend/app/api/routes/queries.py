from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.api.serializers import serialize_analysis_detail, serialize_query_history_item
from app.database.session import get_db
from app.models.models import ActivityLog, CustomerQuery, QueryAnalysis
from app.schemas.schemas import (
    AnalysisDetailResponse,
    AnalyzeQueryRequest,
    PaginatedQueriesResponse,
)
from app.services.analyzer import run_query_analysis

router = APIRouter(prefix="/queries", tags=["Queries"])


@router.get("", response_model=PaginatedQueriesResponse)
def list_queries(
    search: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    solution: Optional[str] = Query(default=None),
    priority: Optional[str] = Query(default=None),
    date_from: Optional[str] = Query(default=None),
    date_to: Optional[str] = Query(default=None),
    include_demo: bool = Query(default=True),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Retrieve paginated query history with search and filtering."""
    q = (
        db.query(CustomerQuery)
        .join(QueryAnalysis)
        .options(joinedload(CustomerQuery.analysis), joinedload(CustomerQuery.escalation))
    )

    if not include_demo:
        q = q.filter(CustomerQuery.is_demo.is_(False))
    if search:
        like = f"%{search.strip()}%"
        q = q.filter(
            (CustomerQuery.query_text.ilike(like))
            | (CustomerQuery.query_code.ilike(like))
            | (CustomerQuery.customer_id.ilike(like))
            | (QueryAnalysis.intent.ilike(like))
        )
    if category:
        q = q.filter(QueryAnalysis.category == category)
    if solution:
        q = q.filter(QueryAnalysis.recommended_solution == solution)
    if priority:
        q = q.filter(QueryAnalysis.priority == priority)
    if date_from:
        try:
            dt_from = datetime.fromisoformat(date_from)
            q = q.filter(CustomerQuery.created_at >= dt_from)
        except ValueError:
            pass
    if date_to:
        try:
            dt_to = datetime.fromisoformat(date_to)
            q = q.filter(CustomerQuery.created_at <= dt_to)
        except ValueError:
            pass

    total = q.count()
    items = (
        q.order_by(CustomerQuery.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return PaginatedQueriesResponse(
        items=[serialize_query_history_item(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{query_id}", response_model=AnalysisDetailResponse)
def get_query_detail(query_id: int, db: Session = Depends(get_db)):
    """Fetch complete analysis details for a single query."""
    record = (
        db.query(CustomerQuery)
        .options(joinedload(CustomerQuery.analysis), joinedload(CustomerQuery.escalation))
        .filter(CustomerQuery.id == query_id)
        .first()
    )
    if not record or not record.analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Query not found")
    return serialize_analysis_detail(record)


@router.post("/{query_id}/reanalyze", response_model=AnalysisDetailResponse)
async def reanalyze_query(query_id: int, db: Session = Depends(get_db)):
    """Re-run AI/rule classification on an existing stored query."""
    record = (
        db.query(CustomerQuery)
        .options(joinedload(CustomerQuery.analysis), joinedload(CustomerQuery.escalation))
        .filter(CustomerQuery.id == query_id)
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Query not found")

    payload = AnalyzeQueryRequest(
        query_text=record.query_text,
        customer_id=record.customer_id,
        department_hint=record.department_hint,
        source=record.source if record.source in ("Email", "Website", "Mobile App", "Live Chat", "Phone") else "Website",
        response_style=record.response_style if record.response_style in ("Professional", "Friendly", "Formal", "Apologetic") else "Professional",
    )
    updated = await run_query_analysis(db, payload, existing_query=record, is_demo=record.is_demo)
    return serialize_analysis_detail(updated)


@router.delete("/{query_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_query(query_id: int, db: Session = Depends(get_db)):
    """Delete a query record and its associated analysis/escalation."""
    record = db.query(CustomerQuery).filter(CustomerQuery.id == query_id).first()
    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Query not found")

    code = record.query_code
    db.delete(record)
    db.add(
        ActivityLog(
            entity_type="query",
            entity_id=code,
            action="Query Deleted",
            details="Record deleted by manager",
            actor="Customer Service Manager",
        )
    )
    db.commit()
    return None
