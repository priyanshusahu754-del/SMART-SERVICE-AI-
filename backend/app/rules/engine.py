import re
from typing import Dict, List, Optional, Tuple
from app.schemas.schemas import AIAnalysisOutput


CATEGORY_RULES: Dict[str, Dict] = {
    "Security & Fraud": {
        "phrases": [
            ("hacked", 4.0),
            ("account takeover", 4.5),
            ("unauthorized transaction", 4.5),
            ("unauthorized access", 4.5),
            ("unauthorized charge", 4.0),
            ("fraud", 4.0),
            ("phishing", 4.0),
            ("stolen", 3.5),
            ("suspicious login", 4.0),
            ("someone else logged", 4.0),
            ("didn't authorize", 4.0),
            ("did not authorize", 4.0),
            ("security breach", 4.5),
            ("compromised", 3.5),
        ],
        "keywords": [("scam", 2.5), ("breach", 2.5), ("identity", 1.8), ("unknown device", 2.5)],
        "department": "Security & Fraud Operations",
    },
    "Payment & Billing": {
        "phrases": [
            ("charged twice", 4.5),
            ("duplicate payment", 4.5),
            ("double charge", 4.5),
            ("double charged", 4.5),
            ("billing error", 4.0),
            ("billing correction", 4.0),
            ("overcharged", 3.8),
            ("invoice discrepancy", 3.5),
            ("payment failed", 3.2),
            ("payment methods", 3.5),
            ("accepted payment", 3.5),
            ("pay with", 2.5),
        ],
        "keywords": [
            ("invoice", 2.0),
            ("billing", 2.2),
            ("payment", 1.8),
            ("charge", 1.5),
            ("charged", 1.8),
            ("transaction", 1.6),
            ("credit card", 1.8),
            ("receipt", 1.6),
        ],
        "department": "Payment Support",
    },
    "Refund & Cancellation": {
        "phrases": [
            ("return policy", 4.0),
            ("refund policy", 4.0),
            ("want a refund", 3.5),
            ("request a refund", 3.5),
            ("cancel my order", 3.8),
            ("cancel subscription", 3.8),
            ("cancel my subscription", 4.0),
            ("cancel my booking", 3.8),
            ("money back", 3.2),
            ("refund dispute", 4.0),
        ],
        "keywords": [("refund", 2.5), ("cancel", 2.2), ("cancellation", 2.5), ("return", 1.5)],
        "department": "Billing & Refunds",
    },
    "Order & Delivery": {
        "phrases": [
            ("where is my order", 4.5),
            ("track my order", 4.5),
            ("order status", 4.2),
            ("order tracking", 4.2),
            ("delivery status", 4.0),
            ("home delivery", 3.5),
            ("shipping status", 3.8),
            ("hasn't arrived", 3.5),
            ("not delivered", 3.5),
            ("package lost", 3.8),
            ("appointment reminder", 3.5),
            ("appointment confirmation", 3.5),
            ("confirm my appointment", 3.5),
        ],
        "keywords": [
            ("delivery", 2.0),
            ("shipping", 2.0),
            ("package", 2.0),
            ("tracking", 2.2),
            ("order", 1.5),
            ("arrived", 1.5),
            ("appointment", 1.8),
        ],
        "department": "Order & Fulfillment",
    },
    "Account & Login": {
        "phrases": [
            ("reset my password", 4.5),
            ("password reset", 4.5),
            ("forgot my password", 4.5),
            ("cannot log in", 4.0),
            ("can't log in", 4.0),
            ("locked out", 3.8),
            ("two-factor", 3.2),
            ("2fa", 3.2),
            ("update my email", 3.2),
            ("change my password", 3.8),
        ],
        "keywords": [("password", 2.5), ("login", 2.2), ("sign in", 2.0), ("username", 2.0), ("account", 1.2)],
        "department": "Account Services",
    },
    "Technical Support": {
        "phrases": [
            ("error code", 4.0),
            ("app crashes", 4.0),
            ("keeps crashing", 4.0),
            ("technical error", 4.0),
            ("server error", 3.8),
            ("not working", 2.8),
            ("won't load", 3.2),
            ("system down", 3.8),
            ("api error", 3.8),
            ("network outage", 3.8),
            ("bug", 2.5),
        ],
        "keywords": [
            ("crash", 2.5),
            ("error", 2.2),
            ("outage", 2.5),
            ("disconnect", 2.2),
            ("troubleshoot", 2.2),
            ("slow", 1.5),
            ("glitch", 2.5),
        ],
        "department": "Technical Support",
    },
    "Product Information": {
        "phrases": [
            ("in stock", 4.0),
            ("product availability", 4.2),
            ("available in", 3.2),
            ("specifications", 3.5),
            ("compatible with", 3.5),
            ("warranty period", 3.5),
            ("how does this work", 3.0),
            ("features of", 3.2),
        ],
        "keywords": [("stock", 2.2), ("available", 1.8), ("warranty", 2.0), ("size", 1.5), ("product", 1.4)],
        "department": "Product Specialists",
    },
    "Customer Complaint": {
        "phrases": [
            ("repeated failures", 4.2),
            ("third time", 3.8),
            ("multiple times", 3.2),
            ("nobody helped", 4.0),
            ("worst service", 4.2),
            ("completely unacceptable", 4.2),
            ("terrible experience", 4.0),
            ("speak to a manager", 4.2),
            ("formal complaint", 4.2),
            ("escalate this", 3.8),
            ("delayed service", 3.2),
            ("still unresolved", 4.0),
        ],
        "keywords": [("unacceptable", 2.8), ("disappointed", 2.4), ("frustrated", 2.4), ("complaint", 2.5), ("rude", 2.5)],
        "department": "Customer Escalations",
    },
    "General Inquiry": {
        "phrases": [
            ("business hours", 4.5),
            ("opening hours", 4.5),
            ("what time do you open", 4.2),
            ("where are you located", 4.0),
            ("contact number", 3.5),
            ("how does your service work", 3.8),
            ("explain how", 3.0),
            ("pricing plans", 3.2),
        ],
        "keywords": [("hours", 2.2), ("location", 2.0), ("faq", 2.5), ("policy", 1.5), ("information", 1.4)],
        "department": "General Support",
    },
}

VERY_NEGATIVE_MARKERS = [
    "hacked", "stolen", "fraud", "scam", "unacceptable", "worst", "furious",
    "lawsuit", "attorney", "sue", "outraged", "repeated failures", "still unresolved",
    "terrible", "horrible", "disgusting", "never again",
]

NEGATIVE_MARKERS = [
    "charged twice", "duplicate", "overcharged", "delayed", "late", "broken",
    "error", "failed", "crash", "cannot", "can't", "won't", "disappointed",
    "frustrated", "problem", "issue", "complaint", "missing", "wrong", "lost",
]

POSITIVE_MARKERS = [
    "thank", "thanks", "great", "love", "awesome", "appreciate", "happy", "helpful", "excellent",
]


def _score_categories(text_lower: str) -> Tuple[str, float, float]:
    scores: Dict[str, float] = {cat: 0.0 for cat in CATEGORY_RULES}
    for cat, rules in CATEGORY_RULES.items():
        for phrase, weight in rules["phrases"]:
            if phrase in text_lower:
                scores[cat] += weight
        for kw, weight in rules["keywords"]:
            if re.search(rf"\b{re.escape(kw)}\b", text_lower):
                scores[cat] += weight

    sorted_cats = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    top_cat, top_score = sorted_cats[0]
    second_score = sorted_cats[1][1] if len(sorted_cats) > 1 else 0.0

    if top_score < 1.4:
        return "Other", top_score, second_score
    return top_cat, top_score, second_score


def _detect_sentiment(text_lower: str, original_text: str) -> str:
    very_neg_hits = sum(1 for m in VERY_NEGATIVE_MARKERS if m in text_lower)
    neg_hits = sum(1 for m in NEGATIVE_MARKERS if m in text_lower)
    pos_hits = sum(1 for m in POSITIVE_MARKERS if m in text_lower)
    exclamations = original_text.count("!")

    if very_neg_hits >= 1 or (neg_hits >= 3 and exclamations >= 1):
        return "Very Negative"
    if neg_hits >= 1:
        return "Negative"
    if pos_hits >= 1:
        return "Positive"
    return "Neutral"


def _is_unclear_query(text_lower: str, top_score: float) -> bool:
    words = re.findall(r"\b\w+\b", text_lower)
    if len(words) <= 3 and top_score < 2.5:
        return True
    vague_only = {"help", "issue", "problem", "hello", "hi", "support", "question", "urgent", "broken"}
    if len(words) <= 5 and all(w in vague_only or len(w) <= 2 for w in words):
        return True
    if top_score < 1.2:
        return True
    return False


def generate_styled_response(
    *,
    solution: str,
    category: str,
    intent: str,
    escalation_required: bool,
    style: str = "Professional",
    is_unclear: bool = False,
) -> str:
    """Generate a polite, accurate, non-fabricating customer response in the requested style."""
    if is_unclear:
        templates = {
            "Professional": (
                "Thank you for contacting our support team. To help you as quickly as possible, "
                "could you please share a few more details about your request—such as your order or account "
                "reference and what issue you are experiencing?"
            ),
            "Friendly": (
                "Hi there! Thanks for reaching out to us. I'd love to help, but I need just a bit more detail "
                "to point you in the right direction. Could you tell me a little more about what you need help with?"
            ),
            "Formal": (
                "Thank you for contacting Customer Support. Your message did not include enough detail for us to "
                "identify the specific issue. Please reply with additional context so our team may assist you."
            ),
            "Apologetic": (
                "Thank you for reaching out, and I apologize for any inconvenience. Could you please share a few "
                "more details about your situation so we can make sure it gets handled properly?"
            ),
        }
        return templates.get(style, templates["Professional"])

    if escalation_required or solution == "Human Support":
        if category == "Security & Fraud":
            core = (
                "We take account security very seriously. Your report has been flagged as high priority and "
                "routed to our Security & Fraud Operations team for immediate investigation. "
                "A specialist will review your account activity and contact you directly. "
                "In the meantime, please avoid sharing any verification codes or passwords."
            )
        elif category == "Payment & Billing":
            core = (
                "We have received your billing inquiry and forwarded it to our Payment Support team "
                "to verify the transaction records. A specialist will review your payment history and "
                "follow up with you shortly."
            )
        else:
            core = (
                f"Your {category.lower()} request has been escalated to our {category} specialists for "
                "personal review. A team member will investigate the details and reach out to you with an update."
            )

        prefixes = {
            "Professional": "Thank you for bringing this to our attention. ",
            "Friendly": "Thanks for letting us know—we're on it! ",
            "Formal": "We acknowledge receipt of your inquiry. ",
            "Apologetic": "We sincerely apologize for the frustration and inconvenience this has caused. ",
        }
        return prefixes.get(style, prefixes["Professional"]) + core

    if solution == "Rule-Based Automation":
        if "password" in intent.lower():
            core = (
                "You can reset your password immediately using our automated self-service flow: "
                "select 'Forgot Password' on the sign-in page, enter your registered email address, "
                "and follow the verification link sent to your inbox."
            )
        elif "order" in intent.lower() or "delivery" in intent.lower():
            core = (
                "Our automated order tracking workflow can retrieve your latest shipment status once your "
                "order number is verified. Please check your confirmation email or enter your order ID "
                "in the Track Order portal for real-time updates."
            )
        elif "appointment" in intent.lower():
            core = (
                "Your appointment confirmation request can be handled by our automated scheduling system. "
                "Please check your registered email or SMS for your confirmation link and reminder details."
            )
        elif "cancel" in intent.lower():
            core = (
                "Standard cancellation requests within the eligible window can be processed through our "
                "automated self-service portal. Please open your Order History and select 'Cancel Request' "
                "to view eligibility and next steps."
            )
        else:
            core = (
                "Your request qualifies for our automated self-service workflow. Please follow the guided "
                "steps in your account portal, and let us know if you need further assistance."
            )

        prefixes = {
            "Professional": "Thank you for contacting us. ",
            "Friendly": "Hi! Happy to help with that. ",
            "Formal": "Thank you for your inquiry. ",
            "Apologetic": "Thank you for your patience. ",
        }
        return prefixes.get(style, prefixes["Professional"]) + core

    # AI Chatbot responses (FAQ / general info - never fabricating account-specific facts)
    if "hours" in intent.lower():
        core = (
            "Our standard customer support hours are Monday through Friday, 8:00 AM to 8:00 PM, "
            "and Saturday from 9:00 AM to 5:00 PM (local time). Self-service tools remain available 24/7."
        )
    elif "payment method" in intent.lower():
        core = (
            "We accept major credit and debit cards (Visa, Mastercard, American Express), digital wallets, "
            "and standard bank transfers. Available options are displayed at checkout."
        )
    elif "refund" in intent.lower() or "return" in intent.lower():
        core = (
            "Under our standard return policy, eligible items in original condition may be returned within "
            "30 days of delivery. Refunds are reviewed once the returned item is received and inspected."
        )
    elif "delivery" in intent.lower() or "shipping" in intent.lower():
        core = (
            "We offer standard and express home delivery options. Exact delivery windows and shipping rates "
            "are calculated at checkout based on your delivery address."
        )
    else:
        core = (
            f"Thank you for your question regarding {category.lower()}. You can find detailed guidance in our "
            "Help Center FAQ, or reply with more specifics if you'd like us to look into anything further."
        )

    prefixes = {
        "Professional": "",
        "Friendly": "Hi there! ",
        "Formal": "Thank you for your inquiry. ",
        "Apologetic": "Thank you for reaching out. ",
    }
    return prefixes.get(style, "") + core


def analyze_with_rules(
    *,
    query_text: str,
    response_style: str = "Professional",
    confidence_threshold: float = 0.72,
    escalation_sensitivity: str = "Balanced",
    auto_escalate_negative_high: bool = True,
) -> Tuple[AIAnalysisOutput, str, Optional[str], Optional[str]]:
    """
    Deterministic rule-based classification, priority scoring, escalation detection,
    and solution recommendation engine.
    Returns (AIAnalysisOutput, explanation, trigger_condition, expected_action).
    """
    text_lower = query_text.lower()
    category, top_score, second_score = _score_categories(text_lower)
    sentiment = _detect_sentiment(text_lower, query_text)
    is_unclear = _is_unclear_query(text_lower, top_score)

    # Confidence calculation based on match strength & margin
    if is_unclear:
        confidence = round(max(0.32, min(0.55, 0.35 + top_score * 0.1)), 2)
    else:
        margin = max(0.0, top_score - second_score)
        raw_conf = 0.62 + min(0.28, top_score * 0.045) + min(0.08, margin * 0.025)
        confidence = round(min(0.97, raw_conf), 2)

    # Determine intent label
    intent = f"{category} Inquiry"
    if category == "Security & Fraud":
        if "hack" in text_lower or "someone else" in text_lower:
            intent = "Suspected Account Compromise"
        elif "unauthorized" in text_lower:
            intent = "Unauthorized Transaction Report"
        else:
            intent = "Security & Fraud Alert"
    elif category == "Payment & Billing":
        if any(p in text_lower for p in ["charged twice", "duplicate", "double charge"]):
            intent = "Duplicate Payment Complaint"
        elif "payment method" in text_lower or "accept" in text_lower:
            intent = "Payment Methods FAQ"
        elif "billing correction" in text_lower or "overcharged" in text_lower:
            intent = "Billing Correction Request"
        else:
            intent = "Payment & Billing Inquiry"
    elif category == "Order & Delivery":
        if any(p in text_lower for p in ["where is", "track", "order status", "delivery status"]):
            intent = "Order Status & Tracking"
        elif "appointment" in text_lower:
            intent = "Appointment Confirmation & Reminder"
        elif "home delivery" in text_lower or "offer" in text_lower:
            intent = "Delivery Options FAQ"
        else:
            intent = "Order & Delivery Inquiry"
    elif category == "Account & Login":
        if "password" in text_lower:
            intent = "Password Reset Request"
        elif "locked" in text_lower or "can't log in" in text_lower or "cannot log in" in text_lower:
            intent = "Account Access Issue"
    elif category == "Refund & Cancellation":
        if "policy" in text_lower:
            intent = "Refund Policy FAQ"
        elif "dispute" in text_lower:
            intent = "Refund Dispute"
        elif "cancel" in text_lower:
            intent = "Cancellation Request"
    elif category == "General Inquiry":
        if "hours" in text_lower:
            intent = "Business Hours FAQ"
        elif "explain" in text_lower or "how does" in text_lower:
            intent = "Service Explanation FAQ"
    elif category == "Customer Complaint":
        intent = "Unresolved Service Complaint"
    elif category == "Technical Support":
        intent = "Technical Error Troubleshooting"
    elif category == "Product Information":
        intent = "Product Availability & Specs"

    # Default priority & complexity
    priority = "Low"
    complexity = "Simple"
    recommended_solution = "AI Chatbot"
    automation_suitability = "Very High"
    escalation_required = False
    escalation_reason: Optional[str] = None
    workflow: Optional[str] = None
    trigger_condition: Optional[str] = None
    expected_action: Optional[str] = None
    department = CATEGORY_RULES.get(category, {}).get("department", "General Support")

    # Determine automation vs chatbot vs human support
    if is_unclear:
        priority = "Medium"
        complexity = "Moderate"
        recommended_solution = "Human Support"
        automation_suitability = "Low"
        escalation_required = True
        escalation_reason = "Query is ambiguous or lacks sufficient context for automated resolution"
        workflow = "Request clarification from customer before routing"
        explanation = (
            "The query is too brief or ambiguous to classify with high confidence. "
            "Rather than guessing, SmartService AI recommends asking the customer for clarification."
        )
    elif category == "Security & Fraud":
        priority = "Critical"
        complexity = "Complex"
        recommended_solution = "Human Support"
        automation_suitability = "Not Suitable"
        escalation_required = True
        escalation_reason = "Security or fraud incident requires immediate human investigation and account protection"
        workflow = "Lock suspicious activity, verify customer identity, and audit access/transaction logs"
        explanation = (
            "Security and fraud reports carry critical risk and cannot be handled by chatbots or automated scripts. "
            "Critical escalation rules mandate immediate routing to Security & Fraud Operations."
        )
    elif category == "Payment & Billing" and any(
        p in text_lower for p in ["charged twice", "duplicate", "double charge", "overcharged", "billing correction", "dispute"]
    ):
        priority = "High"
        complexity = "Complex"
        recommended_solution = "Human Support"
        automation_suitability = "Low"
        escalation_required = True
        escalation_reason = "Payment dispute or duplicate charge requires transaction verification by a specialist"
        workflow = "Verify payment gateway transactions, reconcile invoice records, and process adjustment if confirmed"
        explanation = (
            "Financial discrepancies and duplicate charges require human verification of payment records "
            "and cannot be autonomously approved by AI."
        )
    elif category == "Customer Complaint" or sentiment == "Very Negative":
        priority = "High"
        complexity = "Complex"
        recommended_solution = "Human Support"
        automation_suitability = "Low"
        escalation_required = True
        escalation_reason = "Repeated failure or severe customer dissatisfaction requires empathetic human intervention"
        workflow = "Review prior ticket history, contact customer directly, and offer service recovery"
        explanation = (
            "High emotional urgency or repeated service failures require human judgment, empathy, "
            "and relationship recovery."
        )
    elif category == "Refund & Cancellation" and "dispute" in text_lower:
        priority = "High"
        complexity = "Complex"
        recommended_solution = "Human Support"
        automation_suitability = "Low"
        escalation_required = True
        escalation_reason = "Refund dispute requires policy exception review and manual verification"
        workflow = "Audit order eligibility, review return logs, and issue specialist decision"
        explanation = "Disputed refunds require human review and cannot be resolved through standard FAQ responses."
    elif category == "Technical Support" and any(
        p in text_lower for p in ["outage", "system down", "data loss", "api error", "keeps crashing", "critical"]
    ):
        priority = "High"
        complexity = "Complex"
        recommended_solution = "Human Support"
        automation_suitability = "Low"
        escalation_required = True
        escalation_reason = "Complex technical failure requires engineering or Tier-2 technical diagnosis"
        workflow = "Collect diagnostic logs, reproduce error code, and escalate to Tier-2 Technical Support"
        explanation = "Complex technical errors require diagnostic investigation beyond standard self-service."
    elif (
        (category == "Account & Login" and "password" in text_lower)
        or (category == "Order & Delivery" and any(p in text_lower for p in ["where is", "track", "order status", "appointment"]))
        or (category == "Refund & Cancellation" and "cancel" in text_lower and "dispute" not in text_lower)
    ):
        priority = "Medium" if "cancel" in text_lower else "Low"
        complexity = "Simple"
        recommended_solution = "Rule-Based Automation"
        automation_suitability = "High"
        escalation_required = False
        if "password" in text_lower:
            workflow = "Trigger automated password reset link to verified account email"
            trigger_condition = "Intent == Password Reset Request AND valid account identifier"
            expected_action = "Send time-limited password reset token via email"
        elif "appointment" in text_lower:
            workflow = "Fetch appointment record and dispatch automated confirmation/reminder"
            trigger_condition = "Intent == Appointment Confirmation AND booking reference present"
            expected_action = "Send SMS/Email confirmation with reschedule link"
        elif "cancel" in text_lower:
            workflow = "Evaluate cancellation window rules and execute automated cancellation if eligible"
            trigger_condition = "Order status in [Pending, Processing] AND within policy window"
            expected_action = "Update order state to Cancelled and send confirmation"
        else:
            workflow = "Query fulfillment API with order ID and return live tracking status"
            trigger_condition = "Intent == Order Status & Tracking AND order_id verified"
            expected_action = "Deliver real-time carrier tracking link to customer"
        explanation = (
            "This request follows a predictable, repetitive workflow with clear business rules and "
            "does not require subjective human decision-making."
        )
    elif category == "Technical Support":
        priority = "Medium"
        complexity = "Moderate"
        recommended_solution = "Human Support"
        automation_suitability = "Medium"
        escalation_required = True
        escalation_reason = "Technical troubleshooting requires reviewing user environment and error details"
        workflow = "Gather device/browser details and assign to Technical Support queue"
        explanation = "Moderate technical issues benefit from guided human troubleshooting."
    else:
        # Standard FAQ / General / Product Info / Payment Methods FAQ / Return Policy FAQ
        priority = "Low"
        complexity = "Simple"
        recommended_solution = "AI Chatbot"
        automation_suitability = "Very High"
        escalation_required = False
        workflow = "Match query against verified Knowledge Base / FAQ and deliver instant response"
        explanation = (
            "This is a standard informational inquiry that can be answered accurately from company FAQs "
            "without accessing sensitive account records or requiring employee approval."
        )

    # Apply sensitivity & confidence threshold rules
    if escalation_sensitivity == "Strict" and sentiment in ("Negative", "Very Negative") and not escalation_required:
        priority = "High" if priority == "Low" else priority
        recommended_solution = "Human Support"
        automation_suitability = "Low"
        escalation_required = True
        escalation_reason = "Strict escalation policy triggered due to negative customer sentiment"
        explanation += " Escalated under Strict sensitivity policy."

    if auto_escalate_negative_high and sentiment == "Very Negative" and not escalation_required:
        priority = "High"
        recommended_solution = "Human Support"
        escalation_required = True
        escalation_reason = "Very negative sentiment requires human review"

    if confidence < confidence_threshold and not escalation_required:
        recommended_solution = "Human Support"
        escalation_required = True
        escalation_reason = f"Classification confidence ({confidence:.2f}) is below threshold ({confidence_threshold:.2f})"
        explanation += f" Routed to human support because confidence is below {confidence_threshold:.2f}."

    customer_response = generate_styled_response(
        solution=recommended_solution,
        category=category,
        intent=intent,
        escalation_required=escalation_required,
        style=response_style,
        is_unclear=is_unclear,
    )

    output = AIAnalysisOutput(
        category=category,
        intent=intent,
        sentiment=sentiment,
        priority=priority,
        complexity=complexity,
        confidence=confidence,
        recommended_solution=recommended_solution,
        automation_suitability=automation_suitability,
        escalation_required=escalation_required,
        escalation_reason=escalation_reason,
        recommended_department=department,
        workflow=workflow,
        customer_response=customer_response,
    )
    return output, explanation, trigger_condition, expected_action


def apply_business_rules_override(
    ai_output: AIAnalysisOutput,
    query_text: str,
    confidence_threshold: float = 0.72,
    escalation_sensitivity: str = "Balanced",
    auto_escalate_negative_high: bool = True,
) -> Tuple[AIAnalysisOutput, Optional[str]]:
    """
    Enforce backend business rules over AI output so critical security, fraud,
    payment dispute, or low-confidence cases are NEVER auto-resolved by a chatbot.
    """
    text_lower = query_text.lower()
    override_note: Optional[str] = None

    security_terms = ["hacked", "unauthorized", "fraud", "phishing", "account takeover", "stolen", "breach"]
    payment_dispute_terms = ["charged twice", "duplicate payment", "double charge", "double charged", "unauthorized charge"]

    data = ai_output.model_dump()

    if ai_output.category == "Security & Fraud" or any(t in text_lower for t in security_terms):
        data["category"] = "Security & Fraud"
        data["priority"] = "Critical"
        data["recommended_solution"] = "Human Support"
        data["automation_suitability"] = "Not Suitable"
        data["escalation_required"] = True
        data["escalation_reason"] = data["escalation_reason"] or "Critical security/fraud rule override"
        data["recommended_department"] = "Security & Fraud Operations"
        override_note = "Critical security escalation rule enforced."
    elif any(t in text_lower for t in payment_dispute_terms):
        data["category"] = "Payment & Billing"
        data["priority"] = "High" if data["priority"] in ("Low", "Medium") else data["priority"]
        data["recommended_solution"] = "Human Support"
        data["automation_suitability"] = "Low"
        data["escalation_required"] = True
        data["escalation_reason"] = data["escalation_reason"] or "Payment dispute requires transaction verification"
        data["recommended_department"] = "Payment Support"
        override_note = "Payment dispute escalation rule enforced."
    elif data["confidence"] < confidence_threshold:
        data["recommended_solution"] = "Human Support"
        data["escalation_required"] = True
        data["escalation_reason"] = (
            data["escalation_reason"]
            or f"AI confidence ({data['confidence']:.2f}) below configured threshold ({confidence_threshold:.2f})"
        )
        override_note = "Low-confidence human escalation rule enforced."
    elif auto_escalate_negative_high and data["sentiment"] == "Very Negative":
        data["priority"] = "High" if data["priority"] in ("Low", "Medium") else data["priority"]
        data["recommended_solution"] = "Human Support"
        data["escalation_required"] = True
        data["escalation_reason"] = data["escalation_reason"] or "Very negative sentiment escalation rule"
        override_note = "Sentiment escalation rule enforced."
    elif escalation_sensitivity == "Strict" and data["sentiment"] == "Negative" and data["recommended_solution"] == "AI Chatbot":
        data["recommended_solution"] = "Human Support"
        data["escalation_required"] = True
        data["escalation_reason"] = data["escalation_reason"] or "Strict escalation sensitivity rule"
        override_note = "Strict sensitivity escalation rule enforced."

    return AIAnalysisOutput(**data), override_note
