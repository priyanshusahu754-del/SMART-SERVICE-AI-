from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, field_validator

CategoryType = Literal[
    "Order & Delivery",
    "Payment & Billing",
    "Account & Login",
    "Refund & Cancellation",
    "Technical Support",
    "Product Information",
    "General Inquiry",
    "Customer Complaint",
    "Security & Fraud",
    "Other",
]

SentimentType = Literal["Positive", "Neutral", "Negative", "Very Negative"]
PriorityType = Literal["Low", "Medium", "High", "Critical"]
ComplexityType = Literal["Simple", "Moderate", "Complex"]
SolutionType = Literal["AI Chatbot", "Rule-Based Automation", "Human Support"]
SuitabilityType = Literal["Very High", "High", "Medium", "Low", "Not Suitable"]
SourceType = Literal["Email", "Website", "Mobile App", "Live Chat", "Phone"]
ResponseStyleType = Literal["Professional", "Friendly", "Formal", "Apologetic"]
EscalationStatusType = Literal["Pending", "In Review", "Assigned", "Resolved", "Closed"]


class AIAnalysisOutput(BaseModel):
    """Strict Pydantic schema for validating AI or rule-engine classification output."""

    category: CategoryType
    intent: str = Field(..., min_length=2, max_length=160)
    sentiment: SentimentType
    priority: PriorityType
    complexity: ComplexityType
    confidence: float = Field(..., ge=0.0, le=1.0)
    recommended_solution: SolutionType
    automation_suitability: SuitabilityType
    escalation_required: bool
    escalation_reason: Optional[str] = None
    recommended_department: str = Field(..., min_length=2, max_length=100)
    workflow: Optional[str] = None
    customer_response: str = Field(..., min_length=5)


class AnalyzeQueryRequest(BaseModel):
    query_text: str = Field(..., min_length=3, max_length=4000)
    customer_id: Optional[str] = Field(default=None, max_length=80)
    department_hint: Optional[str] = Field(default=None, max_length=100)
    source: SourceType = "Website"
    response_style: ResponseStyleType = "Professional"

    @field_validator("query_text")
    @classmethod
    def validate_non_empty(cls, value: str) -> str:
        stripped = value.strip()
        if len(stripped) < 3:
            raise ValueError("Customer query must contain at least 3 non-whitespace characters.")
        return stripped


class RegenerateResponseRequest(BaseModel):
    response_style: ResponseStyleType = "Professional"


class AnalysisDetailResponse(BaseModel):
    id: int
    query_id: int
    query_code: str
    query_text: str
    customer_id: Optional[str]
    department_hint: Optional[str]
    source: str
    response_style: str
    is_demo: bool
    category: str
    intent: str
    sentiment: str
    priority: str
    complexity: str
    confidence: float
    recommended_solution: str
    explanation: str
    automation_suitability: str
    escalation_required: bool
    escalation_reason: Optional[str]
    recommended_department: str
    workflow: Optional[str]
    trigger_condition: Optional[str]
    expected_action: Optional[str]
    customer_response: str
    analysis_method: str
    escalation_case_code: Optional[str] = None
    escalation_status: Optional[str] = None
    created_at: datetime


class QueryHistoryItem(BaseModel):
    id: int
    query_code: str
    query_text: str
    customer_id: Optional[str]
    source: str
    is_demo: bool
    category: str
    intent: str
    sentiment: str
    priority: str
    complexity: str
    confidence: float
    recommended_solution: str
    automation_suitability: str
    escalation_required: bool
    recommended_department: str
    analysis_method: str
    escalation_status: Optional[str] = None
    created_at: datetime


class PaginatedQueriesResponse(BaseModel):
    items: List[QueryHistoryItem]
    total: int
    page: int
    page_size: int


class InternalNoteCreate(BaseModel):
    author_name: str = Field(default="Customer Service Manager", min_length=2, max_length=120)
    note_text: str = Field(..., min_length=2, max_length=2000)


class InternalNoteResponse(BaseModel):
    id: int
    author_name: str
    note_text: str
    created_at: datetime


class ActivityLogResponse(BaseModel):
    id: int
    entity_type: str
    entity_id: str
    action: str
    details: Optional[str]
    actor: str
    created_at: datetime


class EscalationUpdateRequest(BaseModel):
    status: Optional[EscalationStatusType] = None
    assigned_department: Optional[str] = Field(default=None, min_length=2, max_length=100)
    priority: Optional[PriorityType] = None


class EscalationCaseResponse(BaseModel):
    id: int
    case_code: str
    query_id: int
    query_code: str
    query_text: str
    customer_id: Optional[str]
    source: str
    category: str
    sentiment: str
    escalation_reason: str
    priority: str
    assigned_department: str
    status: str
    suggested_employee_action: Optional[str]
    customer_response: str
    is_demo: bool
    notes: List[InternalNoteResponse] = []
    history: List[ActivityLogResponse] = []
    created_at: datetime
    updated_at: datetime


class DashboardStatsResponse(BaseModel):
    total_queries: int
    demo_queries: int
    real_queries: int
    chatbot_recommended: int
    automation_recommended: int
    human_support_required: int
    high_priority_cases: int
    estimated_automation_potential_pct: float
    category_distribution: List[dict]
    solution_distribution: List[dict]
    priority_distribution: List[dict]
    sentiment_distribution: List[dict]
    recent_activity: List[dict]
    recent_analyses: List[QueryHistoryItem]


class ScenarioResponse(BaseModel):
    id: int
    title: str
    industry: str
    query_text: str
    source: str
    expected_category: str
    expected_solution: str
    expected_priority: str
    description: str


class DepartmentSchema(BaseModel):
    id: int
    name: str
    description: Optional[str]
    sla_hours: int
    is_active: bool


class DepartmentCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    sla_hours: int = Field(default=24, ge=1, le=720)


class SettingsResponse(BaseModel):
    ai_provider: str
    ai_model: str
    ai_key_configured: bool
    confidence_threshold: float
    escalation_sensitivity: str
    auto_escalate_negative_high: bool
    default_response_style: str
    estimated_minutes_saved_per_auto: float
    hourly_support_cost_usd: float
    user_name: str
    user_email: str
    user_role: str
    departments: List[DepartmentSchema]


class SettingsUpdateRequest(BaseModel):
    ai_provider: Optional[str] = None
    ai_model: Optional[str] = None
    confidence_threshold: Optional[float] = Field(default=None, ge=0.3, le=0.99)
    escalation_sensitivity: Optional[Literal["Conservative", "Balanced", "Strict"]] = None
    auto_escalate_negative_high: Optional[bool] = None
    default_response_style: Optional[ResponseStyleType] = None
    estimated_minutes_saved_per_auto: Optional[float] = Field(default=None, ge=1.0, le=60.0)
    hourly_support_cost_usd: Optional[float] = Field(default=None, ge=5.0, le=500.0)
    user_name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    user_email: Optional[str] = Field(default=None, min_length=5, max_length=180)
    user_role: Optional[str] = Field(default=None, min_length=2, max_length=80)
