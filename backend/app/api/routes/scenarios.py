from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.models import Scenario
from app.schemas.schemas import ScenarioResponse

router = APIRouter(prefix="/scenarios", tags=["Scenarios"])


@router.get("", response_model=List[ScenarioResponse])
def list_scenarios(
    industry: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List predefined demonstration scenarios for testing and manager walkthroughs."""
    q = db.query(Scenario)
    if industry:
        q = q.filter(Scenario.industry == industry)
    return q.order_by(Scenario.id.asc()).all()
