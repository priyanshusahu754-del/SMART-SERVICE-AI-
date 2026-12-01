from collections import Counter, defaultdict
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.api.serializers import serialize_query_history_item
from app.database.session import get_db
from app.models.models import CustomerQuery, QueryAnalysis
from app.schemas.schemas import DashboardStatsResponse

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats", response_model=DashboardStatsResponse)
def get_dashboard_stats(
    include_demo: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    """Compute real-time executive dashboard KPIs and chart distributions from database records."""
    q = (
        db.query(CustomerQuery)
        .options(joinedload(CustomerQuery.analysis), joinedload(CustomerQuery.escalation))
        .order_by(CustomerQuery.created_at.desc())
    )
    if not include_demo:
        q = q.filter(CustomerQuery.is_demo.is_(False))

    records = [r for r in q.all() if r.analysis is not None]
    total = len(records)
    demo_count = sum(1 for r in records if r.is_demo)
    real_count = total - demo_count

    solution_counts = Counter(r.analysis.recommended_solution for r in records)
    category_counts = Counter(r.analysis.category for r in records)
    priority_counts = Counter(r.analysis.priority for r in records)
    sentiment_counts = Counter(r.analysis.sentiment for r in records)

    chatbot_rec = solution_counts.get("AI Chatbot", 0)
    automation_rec = solution_counts.get("Rule-Based Automation", 0)
    human_rec = solution_counts.get("Human Support", 0)
    high_priority = priority_counts.get("High", 0) + priority_counts.get("Critical", 0)

    automation_pct = round(((chatbot_rec + automation_rec) / total) * 100, 1) if total > 0 else 0.0

    # Group activity by date (YYYY-MM-DD)
    by_date = defaultdict(lambda: {"date": "", "total": 0, "automated": 0, "human": 0})
    for r in reversed(records):
        day = r.created_at.strftime("%Y-%m-%d")
        by_date[day]["date"] = day
        by_date[day]["total"] += 1
        if r.analysis.recommended_solution in ("AI Chatbot", "Rule-Based Automation"):
            by_date[day]["automated"] += 1
        else:
            by_date[day]["human"] += 1

    priority_order = ["Low", "Medium", "High", "Critical"]
    sentiment_order = ["Positive", "Neutral", "Negative", "Very Negative"]

    return DashboardStatsResponse(
        total_queries=total,
        demo_queries=demo_count,
        real_queries=real_count,
        chatbot_recommended=chatbot_rec,
        automation_recommended=automation_rec,
        human_support_required=human_rec,
        high_priority_cases=high_priority,
        estimated_automation_potential_pct=automation_pct,
        category_distribution=[
            {"name": k, "value": v} for k, v in category_counts.most_common()
        ],
        solution_distribution=[
            {"name": "AI Chatbot", "value": chatbot_rec},
            {"name": "Rule-Based Automation", "value": automation_rec},
            {"name": "Human Support", "value": human_rec},
        ],
        priority_distribution=[
            {"name": p, "value": priority_counts.get(p, 0)} for p in priority_order
        ],
        sentiment_distribution=[
            {"name": s, "value": sentiment_counts.get(s, 0)} for s in sentiment_order
        ],
        recent_activity=list(by_date.values())[-14:],
        recent_analyses=[serialize_query_history_item(r) for r in records[:8]],
    )
