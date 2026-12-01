import uuid
from typing import Optional
from sqlalchemy.orm import Session

from app.ai.gemini_service import analyze_with_gemini
from app.core.security import sanitize_customer_query
from app.models.models import (
    AISetting,
    ActivityLog,
    CustomerQuery,
    EscalationCase,
    QueryAnalysis,
)
from app.rules.engine import (
    analyze_with_rules,
    apply_business_rules_override,
    generate_styled_response,
)
from app.schemas.schemas import AIAnalysisOutput, AnalyzeQueryRequest


def _generate_code(prefix: str) -> str:
    return f"{prefix}-{uuid.uuid4().hex[:6].upper()}"


def _get_ai_settings(db: Session) -> AISetting:
    setting = db.query(AISetting).first()
    if not setting:
        setting = AISetting()
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting


async def run_query_analysis(
    db: Session,
    payload: AnalyzeQueryRequest,
    *,
    existing_query: Optional[CustomerQuery] = None,
    is_demo: bool = False,
) -> CustomerQuery:
    """
    Analyze a customer query using Gemini AI (if configured) with automatic
    fallback to the deterministic Rule-Based Engine, enforce business overrides,
    persist records, and create an escalation case when required.
    """
    cleaned_query, injection_detected = sanitize_customer_query(payload.query_text)
    ai_cfg = _get_ai_settings(db)

    ai_result: Optional[AIAnalysisOutput] = None
    analysis_method = "Rule-Based Fallback"
    explanation = ""
    trigger_condition: Optional[str] = None
    expected_action: Optional[str] = None

    if not injection_detected and ai_cfg.ai_provider.lower() == "gemini":
        ai_result = await analyze_with_gemini(
            query_text=cleaned_query,
            source=payload.source,
            response_style=payload.response_style,
            model_override=ai_cfg.ai_model,
        )

    if ai_result is not None:
        analysis_method = "Gemini AI"
        ai_result, override_note = apply_business_rules_override(
            ai_result,
            cleaned_query,
            confidence_threshold=ai_cfg.confidence_threshold,
            escalation_sensitivity=ai_cfg.escalation_sensitivity,
            auto_escalate_negative_high=ai_cfg.auto_escalate_negative_high,
        )
        explanation = (
            f"Classified by Gemini AI ({ai_cfg.ai_model}) with {int(ai_result.confidence * 100)}% confidence "
            f"for {ai_result.category} ({ai_result.intent})."
        )
        if override_note:
            explanation += f" Business rule applied: {override_note}"
            analysis_method = "Gemini AI + Business Rules"
    else:
        ai_result, explanation, trigger_condition, expected_action = analyze_with_rules(
            query_text=cleaned_query,
            response_style=payload.response_style,
            confidence_threshold=ai_cfg.confidence_threshold,
            escalation_sensitivity=ai_cfg.escalation_sensitivity,
            auto_escalate_negative_high=ai_cfg.auto_escalate_negative_high,
        )
        if injection_detected:
            explanation += " Input flagged for prompt-injection defense; analyzed safely via rule engine."

    if existing_query is None:
        query_record = CustomerQuery(
            query_code=_generate_code("QRY"),
            query_text=cleaned_query,
            customer_id=payload.customer_id,
            department_hint=payload.department_hint,
            source=payload.source,
            response_style=payload.response_style,
            is_demo=is_demo,
        )
        db.add(query_record)
        db.flush()
    else:
        query_record = existing_query
        query_record.response_style = payload.response_style

    # Respect optional department hint only if not a critical security/fraud override
    recommended_dept = ai_result.recommended_department
    if (
        payload.department_hint
        and ai_result.category != "Security & Fraud"
        and not ai_result.escalation_required
    ):
        recommended_dept = payload.department_hint

    if existing_query and existing_query.analysis:
        analysis = existing_query.analysis
        analysis.category = ai_result.category
        analysis.intent = ai_result.intent
        analysis.sentiment = ai_result.sentiment
        analysis.priority = ai_result.priority
        analysis.complexity = ai_result.complexity
        analysis.confidence = ai_result.confidence
        analysis.recommended_solution = ai_result.recommended_solution
        analysis.explanation = explanation
        analysis.automation_suitability = ai_result.automation_suitability
        analysis.escalation_required = ai_result.escalation_required
        analysis.escalation_reason = ai_result.escalation_reason
        analysis.recommended_department = recommended_dept
        analysis.workflow = ai_result.workflow
        analysis.trigger_condition = trigger_condition
        analysis.expected_action = expected_action
        analysis.customer_response = ai_result.customer_response
        analysis.analysis_method = analysis_method
    else:
        analysis = QueryAnalysis(
            query_id=query_record.id,
            category=ai_result.category,
            intent=ai_result.intent,
            sentiment=ai_result.sentiment,
            priority=ai_result.priority,
            complexity=ai_result.complexity,
            confidence=ai_result.confidence,
            recommended_solution=ai_result.recommended_solution,
            explanation=explanation,
            automation_suitability=ai_result.automation_suitability,
            escalation_required=ai_result.escalation_required,
            escalation_reason=ai_result.escalation_reason,
            recommended_department=recommended_dept,
            workflow=ai_result.workflow,
            trigger_condition=trigger_condition,
            expected_action=expected_action,
            customer_response=ai_result.customer_response,
            analysis_method=analysis_method,
        )
        db.add(analysis)

    # Create or update escalation case if human support / escalation is required
    if ai_result.escalation_required:
        reason = ai_result.escalation_reason or "Escalated for human specialist review"
        action = ai_result.workflow or f"Review customer query and respond via {recommended_dept}"
        if query_record.escalation is None:
            escalation = EscalationCase(
                case_code=_generate_code("ESC"),
                query_id=query_record.id,
                escalation_reason=reason,
                priority=ai_result.priority,
                assigned_department=recommended_dept,
                status="Pending",
                suggested_employee_action=action,
                is_demo=is_demo,
            )
            db.add(escalation)
            db.flush()
            db.add(
                ActivityLog(
                    entity_type="escalation",
                    entity_id=escalation.case_code,
                    action="Escalation Created",
                    details=f"Priority: {ai_result.priority} | Dept: {recommended_dept} | Reason: {reason}",
                    actor=analysis_method,
                )
            )
        else:
            esc = query_record.escalation
            esc.escalation_reason = reason
            esc.priority = ai_result.priority
            esc.assigned_department = recommended_dept
            esc.suggested_employee_action = action

    db.add(
        ActivityLog(
            entity_type="query",
            entity_id=query_record.query_code,
            action="Query Reanalyzed" if existing_query else "Query Analyzed",
            details=f"Solution: {ai_result.recommended_solution} | Category: {ai_result.category} | Method: {analysis_method}",
            actor=analysis_method,
        )
    )

    db.commit()
    db.refresh(query_record)
    return query_record


def regenerate_query_response(db: Session, query_record: CustomerQuery, style: str) -> CustomerQuery:
    """Regenerate customer-facing response in a different tone/style without altering classification."""
    analysis = query_record.analysis
    is_unclear = analysis.confidence < 0.56 and analysis.category == "Other"
    new_response = generate_styled_response(
        solution=analysis.recommended_solution,
        category=analysis.category,
        intent=analysis.intent,
        escalation_required=analysis.escalation_required,
        style=style,
        is_unclear=is_unclear,
    )
    query_record.response_style = style
    analysis.customer_response = new_response
    db.commit()
    db.refresh(query_record)
    return query_record
