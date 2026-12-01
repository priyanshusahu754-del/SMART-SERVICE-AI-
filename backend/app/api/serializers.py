from app.models.models import CustomerQuery, EscalationCase
from app.schemas.schemas import (
    ActivityLogResponse,
    AnalysisDetailResponse,
    EscalationCaseResponse,
    InternalNoteResponse,
    QueryHistoryItem,
)


def serialize_query_history_item(q: CustomerQuery) -> QueryHistoryItem:
    a = q.analysis
    return QueryHistoryItem(
        id=q.id,
        query_code=q.query_code,
        query_text=q.query_text,
        customer_id=q.customer_id,
        source=q.source,
        is_demo=q.is_demo,
        category=a.category,
        intent=a.intent,
        sentiment=a.sentiment,
        priority=a.priority,
        complexity=a.complexity,
        confidence=a.confidence,
        recommended_solution=a.recommended_solution,
        automation_suitability=a.automation_suitability,
        escalation_required=a.escalation_required,
        recommended_department=a.recommended_department,
        analysis_method=a.analysis_method,
        escalation_status=q.escalation.status if q.escalation else None,
        created_at=q.created_at,
    )


def serialize_analysis_detail(q: CustomerQuery) -> AnalysisDetailResponse:
    a = q.analysis
    return AnalysisDetailResponse(
        id=a.id,
        query_id=q.id,
        query_code=q.query_code,
        query_text=q.query_text,
        customer_id=q.customer_id,
        department_hint=q.department_hint,
        source=q.source,
        response_style=q.response_style,
        is_demo=q.is_demo,
        category=a.category,
        intent=a.intent,
        sentiment=a.sentiment,
        priority=a.priority,
        complexity=a.complexity,
        confidence=a.confidence,
        recommended_solution=a.recommended_solution,
        explanation=a.explanation,
        automation_suitability=a.automation_suitability,
        escalation_required=a.escalation_required,
        escalation_reason=a.escalation_reason,
        recommended_department=a.recommended_department,
        workflow=a.workflow,
        trigger_condition=a.trigger_condition,
        expected_action=a.expected_action,
        customer_response=a.customer_response,
        analysis_method=a.analysis_method,
        escalation_case_code=q.escalation.case_code if q.escalation else None,
        escalation_status=q.escalation.status if q.escalation else None,
        created_at=q.created_at,
    )


def serialize_escalation_case(esc: EscalationCase, history_logs: list) -> EscalationCaseResponse:
    q = esc.query
    a = q.analysis
    return EscalationCaseResponse(
        id=esc.id,
        case_code=esc.case_code,
        query_id=q.id,
        query_code=q.query_code,
        query_text=q.query_text,
        customer_id=q.customer_id,
        source=q.source,
        category=a.category,
        sentiment=a.sentiment,
        escalation_reason=esc.escalation_reason,
        priority=esc.priority,
        assigned_department=esc.assigned_department,
        status=esc.status,
        suggested_employee_action=esc.suggested_employee_action,
        customer_response=a.customer_response,
        is_demo=esc.is_demo,
        notes=[
            InternalNoteResponse(
                id=n.id,
                author_name=n.author_name,
                note_text=n.note_text,
                created_at=n.created_at,
            )
            for n in esc.notes
        ],
        history=[
            ActivityLogResponse(
                id=h.id,
                entity_type=h.entity_type,
                entity_id=h.entity_id,
                action=h.action,
                details=h.details,
                actor=h.actor,
                created_at=h.created_at,
            )
            for h in history_logs
        ],
        created_at=esc.created_at,
        updated_at=esc.updated_at,
    )
