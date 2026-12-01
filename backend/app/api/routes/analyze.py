from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.serializers import serialize_analysis_detail
from app.core.config import get_settings
from app.core.security import rate_limiter
from app.database.session import get_db
from app.models.models import CustomerQuery
from app.schemas.schemas import AnalysisDetailResponse, AnalyzeQueryRequest, RegenerateResponseRequest
from app.services.analyzer import regenerate_query_response, run_query_analysis

router = APIRouter(tags=["Analysis"])


@router.post("/analyze", response_model=AnalysisDetailResponse, status_code=status.HTTP_201_CREATED)
async def analyze_query(
    payload: AnalyzeQueryRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Analyze a customer query using AI + business rules (with rule-based fallback)."""
    settings = get_settings()
    rate_limiter.check(request, settings.ANALYZE_RATE_LIMIT_PER_MINUTE)

    query_record = await run_query_analysis(db, payload, is_demo=False)
    return serialize_analysis_detail(query_record)


@router.post("/queries/{query_id}/regenerate-response", response_model=AnalysisDetailResponse)
def regenerate_response(
    query_id: int,
    payload: RegenerateResponseRequest,
    db: Session = Depends(get_db),
):
    """Regenerate the customer-facing response in a different communication style."""
    query_record = db.query(CustomerQuery).filter(CustomerQuery.id == query_id).first()
    if not query_record or not query_record.analysis:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Query not found")

    updated = regenerate_query_response(db, query_record, payload.response_style)
    return serialize_analysis_detail(updated)
