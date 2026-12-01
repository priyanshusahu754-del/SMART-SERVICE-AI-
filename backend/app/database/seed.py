from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from app.models.models import (
    AISetting,
    ActivityLog,
    CustomerQuery,
    Department,
    EscalationCase,
    InternalNote,
    QueryAnalysis,
    Scenario,
    User,
)
from app.rules.engine import analyze_with_rules


SCENARIO_SEED = [
    {
        "title": "Order Delivery Tracking",
        "industry": "E-commerce",
        "query_text": "Hi, where is my order #EC-98412? It was supposed to arrive yesterday and I need the tracking status.",
        "source": "Live Chat",
        "expected_category": "Order & Delivery",
        "expected_solution": "Rule-Based Automation",
        "expected_priority": "Low",
        "description": "Predictable order status lookup suitable for automated fulfillment API workflow.",
    },
    {
        "title": "Self-Service Password Reset",
        "industry": "Telecommunications",
        "query_text": "I forgot my password and need a password reset link for my mobile account portal.",
        "source": "Website",
        "expected_category": "Account & Login",
        "expected_solution": "Rule-Based Automation",
        "expected_priority": "Low",
        "description": "Repetitive credential recovery workflow handled by automated reset token.",
    },
    {
        "title": "Duplicate Payment Charge",
        "industry": "Banking & Payments",
        "query_text": "I was charged twice for my monthly subscription on my credit card statement today. Please fix this duplicate payment.",
        "source": "Email",
        "expected_category": "Payment & Billing",
        "expected_solution": "Human Support",
        "expected_priority": "High",
        "description": "Financial discrepancy requiring transaction verification by Payment Support.",
    },
    {
        "title": "Standard Refund Policy FAQ",
        "industry": "E-commerce",
        "query_text": "What is your return policy and how many days do I have to return an unopened item?",
        "source": "Website",
        "expected_category": "Refund & Cancellation",
        "expected_solution": "AI Chatbot",
        "expected_priority": "Low",
        "description": "Standard policy question answerable directly from company FAQ.",
    },
    {
        "title": "Suspected Account Hacking",
        "industry": "Banking & Payments",
        "query_text": "Urgent! Someone hacked my account and logged in from an unknown device. I see unauthorized activity!",
        "source": "Phone",
        "expected_category": "Security & Fraud",
        "expected_solution": "Human Support",
        "expected_priority": "Critical",
        "description": "Critical security incident triggering immediate escalation to Security & Fraud Operations.",
    },
    {
        "title": "Business Hours Inquiry",
        "industry": "Healthcare",
        "query_text": "What are your business hours and clinic opening hours on Saturday?",
        "source": "Website",
        "expected_category": "General Inquiry",
        "expected_solution": "AI Chatbot",
        "expected_priority": "Low",
        "description": "Common informational FAQ handled instantly by AI Chatbot.",
    },
    {
        "title": "Delayed Service Complaint",
        "industry": "Travel & Hospitality",
        "query_text": "My airport transfer was delayed by two hours and nobody helped us at the terminal. Very disappointed.",
        "source": "Email",
        "expected_category": "Customer Complaint",
        "expected_solution": "Human Support",
        "expected_priority": "High",
        "description": "Service failure complaint requiring empathetic human follow-up.",
    },
    {
        "title": "Appointment Confirmation Request",
        "industry": "Healthcare",
        "query_text": "Can you send me an appointment confirmation and reminder for my dental checkup next Tuesday?",
        "source": "Mobile App",
        "expected_category": "Order & Delivery",
        "expected_solution": "Rule-Based Automation",
        "expected_priority": "Low",
        "description": "Structured scheduling confirmation handled by automated reminder workflow.",
    },
    {
        "title": "Critical Technical Error",
        "industry": "Education",
        "query_text": "Our university portal keeps crashing with server error 502 during final exam submissions!",
        "source": "Email",
        "expected_category": "Technical Support",
        "expected_solution": "Human Support",
        "expected_priority": "High",
        "description": "High-impact technical failure requiring Tier-2 engineering diagnosis.",
    },
    {
        "title": "Standard Order Cancellation",
        "industry": "E-commerce",
        "query_text": "Please cancel my order #EC-77210 before it ships.",
        "source": "Live Chat",
        "expected_category": "Refund & Cancellation",
        "expected_solution": "Rule-Based Automation",
        "expected_priority": "Medium",
        "description": "Pre-shipment cancellation following predefined eligibility rules.",
    },
    {
        "title": "Unauthorized Card Transaction",
        "industry": "Banking & Payments",
        "query_text": "There is an unauthorized transaction of $480 on my account that I did not authorize.",
        "source": "Phone",
        "expected_category": "Security & Fraud",
        "expected_solution": "Human Support",
        "expected_priority": "Critical",
        "description": "Fraud alert requiring immediate human security intervention.",
    },
    {
        "title": "Product Availability Question",
        "industry": "E-commerce",
        "query_text": "Is the wireless noise-canceling headset currently in stock in midnight black?",
        "source": "Website",
        "expected_category": "Product Information",
        "expected_solution": "AI Chatbot",
        "expected_priority": "Low",
        "description": "Catalog availability question suitable for AI Chatbot.",
    },
    {
        "title": "Billing Correction Request",
        "industry": "Telecommunications",
        "query_text": "My internet bill shows an overcharged roaming fee. I need a billing correction on this invoice.",
        "source": "Email",
        "expected_category": "Payment & Billing",
        "expected_solution": "Human Support",
        "expected_priority": "High",
        "description": "Invoice dispute requiring billing specialist review.",
    },
    {
        "title": "Repeated Unresolved Failures",
        "industry": "Telecommunications",
        "query_text": "This is the third time my fiber connection dropped this week and my ticket is still unresolved. Completely unacceptable!",
        "source": "Phone",
        "expected_category": "Customer Complaint",
        "expected_solution": "Human Support",
        "expected_priority": "High",
        "description": "Repeated failure with high dissatisfaction requiring escalation manager.",
    },
    {
        "title": "Basic Service Explanation",
        "industry": "Education",
        "query_text": "Could you explain how your online certification courses and exam proctoring work?",
        "source": "Website",
        "expected_category": "General Inquiry",
        "expected_solution": "AI Chatbot",
        "expected_priority": "Low",
        "description": "General service overview answered cleanly by AI Chatbot.",
    },
    {
        "title": "Accepted Payment Methods FAQ",
        "industry": "Travel & Hospitality",
        "query_text": "What payment methods do you accept for hotel reservations?",
        "source": "Live Chat",
        "expected_category": "Payment & Billing",
        "expected_solution": "AI Chatbot",
        "expected_priority": "Low",
        "description": "Standard payment FAQ answered without accessing sensitive data.",
    },
]


DEMO_QUERIES = [
    ("QRY-DEMO01", "CUST-1042", "Website", "What are your business hours for customer support?", 6),
    ("QRY-DEMO02", "CUST-1088", "Live Chat", "Where is my order #ORD-5519? Can I get the tracking status?", 5),
    ("QRY-DEMO03", "CUST-1104", "Email", "I was charged twice for my monthly plan today. Please verify this duplicate payment.", 5),
    ("QRY-DEMO04", "CUST-1129", "Phone", "Urgent! Someone hacked my account and made an unauthorized transaction!", 4),
    ("QRY-DEMO05", "CUST-1150", "Website", "I forgot my password and need a password reset link.", 4),
    ("QRY-DEMO06", "CUST-1182", "Mobile App", "What payment methods do you accept for annual subscriptions?", 3),
    ("QRY-DEMO07", "CUST-1205", "Email", "This is the third time my issue is still unresolved. Completely unacceptable service!", 3),
    ("QRY-DEMO08", "CUST-1219", "Live Chat", "Is the ergonomic office chair currently in stock?", 2),
    ("QRY-DEMO09", "CUST-1244", "Website", "Can you send me an appointment confirmation for tomorrow?", 2),
    ("QRY-DEMO10", "CUST-1260", "Email", "The mobile app keeps crashing with server error 500 when exporting reports.", 1),
    ("QRY-DEMO11", "CUST-1291", "Website", "What is your return policy for electronics?", 1),
    ("QRY-DEMO12", "CUST-1305", "Live Chat", "Please cancel my order #ORD-6620 before dispatch.", 0),
]


def seed_database(db: Session) -> None:
    """Seed initial tables with realistic enterprise demo data on first installation."""
    if db.query(User).count() == 0:
        db.add(
            User(
                name="Sarah Mitchell",
                email="sarah.mitchell@smartservice.ai",
                role="Customer Service Manager",
                department="Operations Management",
                avatar_initials="SM",
            )
        )

    if db.query(Department).count() == 0:
        departments = [
            Department(name="General Support", description="Frontline FAQ and general inquiries", sla_hours=24),
            Department(name="Order & Fulfillment", description="Order tracking, shipping, and delivery", sla_hours=12),
            Department(name="Payment Support", description="Billing discrepancies, invoices, and duplicate charges", sla_hours=8),
            Department(name="Billing & Refunds", description="Cancellations, returns, and refund disputes", sla_hours=12),
            Department(name="Account Services", description="Login, password, and profile access", sla_hours=12),
            Department(name="Technical Support", description="Application errors, bugs, and outages", sla_hours=6),
            Department(name="Product Specialists", description="Product availability and specifications", sla_hours=24),
            Department(name="Customer Escalations", description="Repeated complaints and executive recovery", sla_hours=4),
            Department(name="Security & Fraud Operations", description="Account compromise and unauthorized activity", sla_hours=1),
        ]
        db.add_all(departments)

    if db.query(AISetting).count() == 0:
        db.add(AISetting())

    if db.query(Scenario).count() == 0:
        for item in SCENARIO_SEED:
            db.add(Scenario(**item))

    db.commit()

    # Seed realistic demo queries, analyses, and escalations only if DB has no queries yet
    if db.query(CustomerQuery).count() == 0:
        now = datetime.now(timezone.utc)
        esc_counter = 1
        for code, cust_id, source, text, days_ago in DEMO_QUERIES:
            created_ts = now - timedelta(days=days_ago, hours=(esc_counter * 2) % 12)
            output, explanation, trigger_cond, expected_act = analyze_with_rules(query_text=text)

            q = CustomerQuery(
                query_code=code,
                query_text=text,
                customer_id=cust_id,
                source=source,
                response_style="Professional",
                is_demo=True,
                created_at=created_ts,
            )
            db.add(q)
            db.flush()

            analysis = QueryAnalysis(
                query_id=q.id,
                category=output.category,
                intent=output.intent,
                sentiment=output.sentiment,
                priority=output.priority,
                complexity=output.complexity,
                confidence=output.confidence,
                recommended_solution=output.recommended_solution,
                explanation=explanation,
                automation_suitability=output.automation_suitability,
                escalation_required=output.escalation_required,
                escalation_reason=output.escalation_reason,
                recommended_department=output.recommended_department,
                workflow=output.workflow,
                trigger_condition=trigger_cond,
                expected_action=expected_act,
                customer_response=output.customer_response,
                analysis_method="Rule-Based Fallback",
                created_at=created_ts,
            )
            db.add(analysis)

            if output.escalation_required:
                case_code = f"ESC-DEMO{esc_counter:02d}"
                status = "In Review" if esc_counter == 1 else "Pending"
                esc = EscalationCase(
                    case_code=case_code,
                    query_id=q.id,
                    escalation_reason=output.escalation_reason or "Human review required",
                    priority=output.priority,
                    assigned_department=output.recommended_department,
                    status=status,
                    suggested_employee_action=output.workflow,
                    is_demo=True,
                    created_at=created_ts,
                    updated_at=created_ts,
                )
                db.add(esc)
                db.flush()

                if esc_counter == 1:
                    db.add(
                        InternalNote(
                            escalation_id=esc.id,
                            author_name="Sarah Mitchell",
                            note_text="Verified payment gateway logs; awaiting settlement confirmation before refund.",
                            created_at=created_ts + timedelta(hours=1),
                        )
                    )
                db.add(
                    ActivityLog(
                        entity_type="escalation",
                        entity_id=case_code,
                        action="Escalation Created",
                        details=f"Demo seed escalation | Priority: {output.priority}",
                        actor="System Seed",
                        created_at=created_ts,
                    )
                )
                esc_counter += 1

        db.commit()
