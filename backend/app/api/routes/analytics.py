import csv
import io
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session, joinedload

from app.database.session import get_db
from app.models.models import AISetting, CustomerQuery

router = APIRouter(prefix="/analytics", tags=["Analytics"])


def _filter_queries_by_range(
    db: Session,
    days: Optional[int],
    date_from: Optional[str],
    date_to: Optional[str],
    include_demo: bool,
):
    q = (
        db.query(CustomerQuery)
        .options(joinedload(CustomerQuery.analysis), joinedload(CustomerQuery.escalation))
        .order_by(CustomerQuery.created_at.asc())
    )
    if not include_demo:
        q = q.filter(CustomerQuery.is_demo.is_(False))

    now = datetime.now(timezone.utc)
    if date_from:
        try:
            q = q.filter(CustomerQuery.created_at >= datetime.fromisoformat(date_from))
        except ValueError:
            pass
    elif days:
        q = q.filter(CustomerQuery.created_at >= now - timedelta(days=days))

    if date_to:
        try:
            q = q.filter(CustomerQuery.created_at <= datetime.fromisoformat(date_to))
        except ValueError:
            pass

    return [r for r in q.all() if r.analysis is not None]


@router.get("")
def get_analytics(
    days: Optional[int] = Query(default=30, ge=1, le=365),
    date_from: Optional[str] = Query(default=None),
    date_to: Optional[str] = Query(default=None),
    include_demo: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    """Return detailed management reports & analytics from actual database records."""
    records = _filter_queries_by_range(db, days, date_from, date_to, include_demo)
    total = len(records)

    cat_counts = Counter(r.analysis.category for r in records)
    sol_counts = Counter(r.analysis.recommended_solution for r in records)
    sent_counts = Counter(r.analysis.sentiment for r in records)
    prio_counts = Counter(r.analysis.priority for r in records)
    suit_counts = Counter(r.analysis.automation_suitability for r in records)

    escalated = sum(1 for r in records if r.analysis.escalation_required)
    escalation_pct = round((escalated / total) * 100, 1) if total > 0 else 0.0

    # Monthly volume & trends
    monthly = defaultdict(lambda: {"month": "", "total": 0, "chatbot": 0, "automation": 0, "human": 0})
    daily = defaultdict(lambda: {"date": "", "total": 0, "negative": 0, "high_priority": 0})

    for r in records:
        m_key = r.created_at.strftime("%Y-%m")
        monthly[m_key]["month"] = m_key
        monthly[m_key]["total"] += 1
        if r.analysis.recommended_solution == "AI Chatbot":
            monthly[m_key]["chatbot"] += 1
        elif r.analysis.recommended_solution == "Rule-Based Automation":
            monthly[m_key]["automation"] += 1
        else:
            monthly[m_key]["human"] += 1

        d_key = r.created_at.strftime("%Y-%m-%d")
        daily[d_key]["date"] = d_key
        daily[d_key]["total"] += 1
        if r.analysis.sentiment in ("Negative", "Very Negative"):
            daily[d_key]["negative"] += 1
        if r.analysis.priority in ("High", "Critical"):
            daily[d_key]["high_priority"] += 1

    return {
        "total_queries": total,
        "escalation_count": escalated,
        "escalation_percentage": escalation_pct,
        "category_distribution": [{"name": k, "value": v} for k, v in cat_counts.most_common()],
        "recommendation_distribution": [
            {"name": "AI Chatbot", "value": sol_counts.get("AI Chatbot", 0)},
            {"name": "Rule-Based Automation", "value": sol_counts.get("Rule-Based Automation", 0)},
            {"name": "Human Support", "value": sol_counts.get("Human Support", 0)},
        ],
        "sentiment_distribution": [
            {"name": s, "value": sent_counts.get(s, 0)}
            for s in ["Positive", "Neutral", "Negative", "Very Negative"]
        ],
        "priority_distribution": [
            {"name": p, "value": prio_counts.get(p, 0)}
            for p in ["Low", "Medium", "High", "Critical"]
        ],
        "automation_suitability_distribution": [
            {"name": s, "value": suit_counts.get(s, 0)}
            for s in ["Very High", "High", "Medium", "Low", "Not Suitable"]
        ],
        "monthly_volume": list(monthly.values()),
        "daily_trends": list(daily.values()),
    }


@router.get("/automation-insights")
def get_automation_insights(
    include_demo: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    """Return automation opportunity insights and category-by-category suitability explanations."""
    records = _filter_queries_by_range(db, None, None, None, include_demo)
    total = len(records)

    chatbot_count = sum(1 for r in records if r.analysis.recommended_solution == "AI Chatbot")
    rule_auto_count = sum(1 for r in records if r.analysis.recommended_solution == "Rule-Based Automation")
    human_count = sum(1 for r in records if r.analysis.recommended_solution == "Human Support")
    suitable_total = chatbot_count + rule_auto_count
    suitable_pct = round((suitable_total / total) * 100, 1) if total > 0 else 0.0

    ai_cfg = db.query(AISetting).first()
    mins_per_auto = ai_cfg.estimated_minutes_saved_per_auto if ai_cfg else 6.0
    hourly_cost = ai_cfg.hourly_support_cost_usd if ai_cfg else 28.0
    estimated_hours_saved = round((suitable_total * mins_per_auto) / 60.0, 1)
    estimated_savings_usd = round(estimated_hours_saved * hourly_cost, 2)

    category_reasons = {
        "General Inquiry": "Very high automation potential: answers come directly from verified company FAQs without sensitive account access.",
        "Product Information": "Very high automation potential: catalog specs and stock availability follow structured knowledge base lookups.",
        "Order & Delivery": "High automation potential: tracking status and appointment confirmations follow predictable API workflows.",
        "Account & Login": "High automation potential: password resets and standard access steps follow rule-based verification flows.",
        "Refund & Cancellation": "Moderate automation potential: policy FAQs and pre-shipment cancellations automate cleanly, while disputes require human review.",
        "Technical Support": "Low to moderate automation potential: basic diagnostics can be guided, but complex errors require Tier-2 engineers.",
        "Payment & Billing": "Low automation potential: payment FAQs automate easily, but duplicate charges and disputes require human verification.",
        "Customer Complaint": "Human intervention required: repeated failures and negative sentiment demand empathy and service recovery.",
        "Security & Fraud": "Human intervention required: account compromise and unauthorized transactions are strictly blocked from automation.",
        "Other": "Human review recommended: ambiguous queries require clarification before routing.",
    }

    by_cat = defaultdict(lambda: {"total": 0, "automated": 0, "chatbot": 0, "rule_auto": 0, "human": 0})
    for r in records:
        cat = r.analysis.category
        by_cat[cat]["total"] += 1
        sol = r.analysis.recommended_solution
        if sol == "AI Chatbot":
            by_cat[cat]["chatbot"] += 1
            by_cat[cat]["automated"] += 1
        elif sol == "Rule-Based Automation":
            by_cat[cat]["rule_auto"] += 1
            by_cat[cat]["automated"] += 1
        else:
            by_cat[cat]["human"] += 1

    category_opportunities = []
    for cat, stats in by_cat.items():
        pct = round((stats["automated"] / stats["total"]) * 100, 1) if stats["total"] else 0.0
        if pct >= 80:
            level = "Very High"
        elif pct >= 55:
            level = "High"
        elif pct >= 30:
            level = "Moderate"
        elif pct > 0:
            level = "Low"
        else:
            level = "Human Intervention Required"

        category_opportunities.append(
            {
                "category": cat,
                "total": stats["total"],
                "automated": stats["automated"],
                "chatbot": stats["chatbot"],
                "rule_automation": stats["rule_auto"],
                "human": stats["human"],
                "automation_percentage": pct,
                "potential_level": level,
                "rationale": category_reasons.get(cat, "Evaluated based on query complexity and escalation rules."),
            }
        )

    category_opportunities.sort(key=lambda x: x["automation_percentage"], reverse=True)

    return {
        "total_queries": total,
        "suitable_for_automation": suitable_total,
        "automation_percentage": suitable_pct,
        "chatbot_suitable": chatbot_count,
        "rule_automation_suitable": rule_auto_count,
        "human_required": human_count,
        "assumptions": {
            "minutes_saved_per_automated_query": mins_per_auto,
            "hourly_support_cost_usd": hourly_cost,
            "estimated_hours_saved": estimated_hours_saved,
            "estimated_cost_savings_usd": estimated_savings_usd,
        },
        "category_opportunities": category_opportunities,
    }


@router.get("/export")
def export_analytics_csv(
    days: Optional[int] = Query(default=30, ge=1, le=365),
    date_from: Optional[str] = Query(default=None),
    date_to: Optional[str] = Query(default=None),
    include_demo: bool = Query(default=True),
    db: Session = Depends(get_db),
):
    """Export filtered query analyses to CSV."""
    records = _filter_queries_by_range(db, days, date_from, date_to, include_demo)

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Query Code",
        "Created At",
        "Source",
        "Customer ID",
        "Is Demo",
        "Category",
        "Intent",
        "Sentiment",
        "Priority",
        "Complexity",
        "Confidence",
        "Recommended Solution",
        "Automation Suitability",
        "Escalation Required",
        "Recommended Department",
        "Analysis Method",
        "Customer Query",
    ])
    for r in records:
        a = r.analysis
        writer.writerow([
            r.query_code,
            r.created_at.isoformat(),
            r.source,
            r.customer_id or "",
            r.is_demo,
            a.category,
            a.intent,
            a.sentiment,
            a.priority,
            a.complexity,
            a.confidence,
            a.recommended_solution,
            a.automation_suitability,
            a.escalation_required,
            a.recommended_department,
            a.analysis_method,
            r.query_text,
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=smartservice_analytics_report.csv"},
    )
