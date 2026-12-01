from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from app.main import app


def test_health_and_seed_data():
    with TestClient(app) as client:
        res = client.get("/api/health")
        assert res.status_code == 200
        assert res.json()["status"] == "ok"

        scenarios = client.get("/api/scenarios")
        assert scenarios.status_code == 200
        assert len(scenarios.json()) >= 15


def test_basic_faq_recommends_chatbot():
    with TestClient(app) as client:
        res = client.post(
            "/api/analyze",
            json={"query_text": "What are your business hours on weekends?", "source": "Website"},
        )
        assert res.status_code == 201
        data = res.json()
        assert data["recommended_solution"] == "AI Chatbot"
        assert data["escalation_required"] is False


def test_password_reset_recommends_automation():
    with TestClient(app) as client:
        res = client.post(
            "/api/analyze",
            json={"query_text": "I forgot my password and need a password reset link.", "source": "Website"},
        )
        assert res.status_code == 201
        data = res.json()
        assert data["category"] == "Account & Login"
        assert data["recommended_solution"] == "Rule-Based Automation"


def test_order_tracking_recommends_automation():
    with TestClient(app) as client:
        res = client.post(
            "/api/analyze",
            json={"query_text": "Where is my order #ORD-12345? Can I get the tracking status?", "source": "Live Chat"},
        )
        assert res.status_code == 201
        data = res.json()
        assert data["category"] == "Order & Delivery"
        assert data["recommended_solution"] == "Rule-Based Automation"


def test_duplicate_payment_recommends_human_support():
    with TestClient(app) as client:
        res = client.post(
            "/api/analyze",
            json={"query_text": "I was charged twice for my subscription today. Please fix this duplicate payment.", "source": "Email"},
        )
        assert res.status_code == 201
        data = res.json()
        assert data["category"] == "Payment & Billing"
        assert data["recommended_solution"] == "Human Support"
        assert data["escalation_required"] is True
        assert data["priority"] in ("High", "Critical")


def test_account_hacking_triggers_critical_escalation():
    with TestClient(app) as client:
        res = client.post(
            "/api/analyze",
            json={"query_text": "Someone hacked my account and made an unauthorized transaction!", "source": "Phone"},
        )
        assert res.status_code == 201
        data = res.json()
        assert data["category"] == "Security & Fraud"
        assert data["priority"] == "Critical"
        assert data["recommended_solution"] == "Human Support"
        assert data["escalation_required"] is True
        assert data["escalation_case_code"] is not None


def test_serious_unresolved_complaint_triggers_human_support():
    with TestClient(app) as client:
        res = client.post(
            "/api/analyze",
            json={
                "query_text": "This is the third time my service failed and my issue is still unresolved. Completely unacceptable!",
                "source": "Email",
            },
        )
        assert res.status_code == 201
        data = res.json()
        assert data["recommended_solution"] == "Human Support"
        assert data["escalation_required"] is True


def test_unclear_query_requests_clarification():
    with TestClient(app) as client:
        res = client.post(
            "/api/analyze",
            json={"query_text": "help problem", "source": "Live Chat"},
        )
        assert res.status_code == 201
        data = res.json()
        assert data["recommended_solution"] == "Human Support"
        assert "detail" in data["customer_response"].lower() or "clarification" in data["explanation"].lower()


def test_ai_api_failure_activates_fallback_engine():
    with TestClient(app) as client:
        with patch("app.services.analyzer.analyze_with_gemini", new=AsyncMock(return_value=None)):
            res = client.post(
                "/api/analyze",
                json={"query_text": "What payment methods do you accept?", "source": "Website"},
            )
            assert res.status_code == 201
            data = res.json()
            assert data["analysis_method"] == "Rule-Based Fallback"
            assert data["recommended_solution"] == "AI Chatbot"


def test_dashboard_escalations_and_settings_endpoints():
    with TestClient(app) as client:
        stats = client.get("/api/dashboard/stats")
        assert stats.status_code == 200
        assert stats.json()["total_queries"] > 0

        escs = client.get("/api/escalations")
        assert escs.status_code == 200
        esc_list = escs.json()
        assert len(esc_list) > 0

        first_id = esc_list[0]["id"]
        patch_res = client.patch(f"/api/escalations/{first_id}", json={"status": "Assigned"})
        assert patch_res.status_code == 200
        assert patch_res.json()["status"] == "Assigned"

        note_res = client.post(
            f"/api/escalations/{first_id}/notes",
            json={"author_name": "Test Manager", "note_text": "Investigating now"},
        )
        assert note_res.status_code == 201

        csv_res = client.get("/api/analytics/export")
        assert csv_res.status_code == 200
        assert "Query Code" in csv_res.text

        settings_res = client.get("/api/settings")
        assert settings_res.status_code == 200
        assert "gemini_api_key" not in settings_res.text.lower()


def test_database_error_handled_gracefully():
    with TestClient(app, raise_server_exceptions=False) as client:
        with patch("app.api.routes.dashboard.CustomerQuery") as mock_q:
            mock_q.side_effect = SQLAlchemyError("Simulated DB error")
            # Call an endpoint that triggers SQLAlchemyError inside route
            with patch("sqlalchemy.orm.Session.query", side_effect=SQLAlchemyError("Simulated DB error")):
                res = client.get("/api/scenarios")
                assert res.status_code == 503
                assert "database error" in res.json()["detail"].lower()
