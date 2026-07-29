"""
Comprehensive test suite for Juggernaut AI Agent.

Covers:
  - Market Analysis endpoint (auth, validation, response shape)
  - Return Prediction endpoint
  - Investor Discovery endpoint
  - Investor Scoring endpoint
  - Outreach Generation endpoint
  - Report Generation endpoint
  - Dashboard metrics endpoint
  - Database CRUD operations
  - AI agent unit tests (offline — no real OpenAI call)
  - Security: no str(e) in HTTP 500 bodies
  - End-to-end workflow: login → analysis → returns → discover → score → outreach → report
"""

import pytest
from unittest.mock import patch, AsyncMock, MagicMock
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _register_and_login(client: TestClient, *, suffix: str = "") -> str:
    """Register a fresh user and return a valid Bearer token."""
    uname = f"wfuser{suffix}"
    client.post(
        "/api/v1/auth/register",
        json={
            "email": f"{uname}@juggernautcapital.com",
            "username": uname,
            "password": "StrongPass1!",
        },
    )
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": uname, "password": "StrongPass1!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# MOCK: prevents real OpenAI calls during unit tests
# ---------------------------------------------------------------------------

MOCK_MARKET_JSON = """{
  "league": "WNBA",
  "viewership": {"current": 500000, "yoy_growth": 0.21, "trend": "increasing", "forecast_2027": 800000},
  "attendance": {"avg_per_game": 6615, "yoy_growth": 0.16, "capacity_utilization": 0.78},
  "sponsorship": {"total_revenue": 60000000.0, "yoy_growth": 0.18, "major_sponsors": ["Nike","Google"]},
  "media_rights": {"current_deal_value": 200000000.0, "expiration": "2025", "projected_next_deal": 800000000.0},
  "sentiment": {"score": 0.82, "trending_topics": ["Caitlin Clark", "record viewership"]},
  "investment_score": 8.5,
  "recommendation": "Strong Buy",
  "analysis_date": "2026-01-01T00:00:00+00:00"
}"""

MOCK_RETURNS_JSON = """{
  "investment_scenario": {"initial_investment": 50000000, "ownership_stake": 0.15, "investment_date": "2026-Q3"},
  "revenue_forecast": {"2027": 80000000, "2028": 100000000, "2029": 125000000, "2030": 160000000, "2031": 200000000},
  "valuation_forecast": {"2027": 600000000, "2028": 800000000, "2029": 1000000000, "2030": 1300000000, "2031": 1600000000},
  "returns": {"roi_5_year": 3.8, "irr": 0.32, "moic": 4.8, "payback_period_years": 3},
  "scenarios": {
    "best_case": {"irr": 0.45, "roi": 6.0},
    "base_case": {"irr": 0.32, "roi": 3.8},
    "worst_case": {"irr": 0.12, "roi": 1.5}
  },
  "risk_factors": ["Market volatility", "Franchise valuation uncertainty"]
}"""

MOCK_INVESTORS_JSON = """{
  "total_found": 2,
  "investors": [
    {
      "investor_id": "INV_001",
      "name": "Arctos Partners",
      "type": "Private Equity",
      "score": 92,
      "fit_analysis": {
        "sports_history": {"score": 95, "investments": ["Warriors"], "evidence": "Major sports PE firm"},
        "womens_sports_focus": {"score": 80, "evidence": "Expanding focus"},
        "capacity": {"score": 90, "aum": 10000000000, "typical_check_size": 100000000},
        "geographic": {"score": 88, "location": "Dallas, TX"},
        "network": {"score": 85, "connections": "Extensive sports network"}
      },
      "contact_info": {"primary_contact": "Doc O'Connor", "title": "Managing Partner", "email": "contact@arctos.com", "linkedin": "linkedin.com/in/doc", "website": "arctos.com"},
      "recommended_approach": "Lead with sports data thesis",
      "key_value_props": ["High growth", "Undervalued"],
      "potential_objections": ["Liquidity concerns"]
    },
    {
      "investor_id": "INV_002",
      "name": "Harris Blitzer",
      "type": "Family Office",
      "score": 88,
      "fit_analysis": {
        "sports_history": {"score": 90, "investments": ["76ers"], "evidence": "Multi-sport owner"},
        "womens_sports_focus": {"score": 85, "evidence": "NWSL ownership"},
        "capacity": {"score": 82, "aum": 5000000000, "typical_check_size": 50000000},
        "geographic": {"score": 80, "location": "Philadelphia, PA"},
        "network": {"score": 88, "connections": "Strong NBA/NHL connections"}
      },
      "contact_info": {"primary_contact": "Josh Harris", "title": "Managing Partner", "email": "info@hbse.com", "linkedin": "linkedin.com/in/jharris", "website": "hbse.com"},
      "recommended_approach": "Highlight NWSL synergies",
      "key_value_props": ["Portfolio synergy", "Brand growth"],
      "potential_objections": ["Capital allocation"]
    }
  ]
}"""

MOCK_OUTREACH_JSON = """{
  "subject": "WNBA Investment Opportunity — 32% IRR Projection",
  "body": "Dear Arctos Partners team, we are reaching out regarding a compelling investment...",
  "key_points": ["21% viewership growth", "32% projected IRR", "Strong Buy recommendation"],
  "call_to_action": "Schedule a 30-minute call this week"
}"""


# ---------------------------------------------------------------------------
# 1. Market Analysis
# ---------------------------------------------------------------------------

class TestMarketAnalysis:

    def test_requires_auth(self, client: TestClient):
        resp = client.post("/api/v1/analysis/market", json={"league": "WNBA", "timeframe": "5Y"})
        assert resp.status_code in (401, 403)

    def test_invalid_league_422(self, client: TestClient):
        token = _register_and_login(client, suffix="ma1")
        resp = client.post(
            "/api/v1/analysis/market",
            json={"league": "NFL", "timeframe": "5Y"},
            headers=_auth(token),
        )
        assert resp.status_code == 422

    def test_invalid_timeframe_422(self, client: TestClient):
        token = _register_and_login(client, suffix="ma2")
        resp = client.post(
            "/api/v1/analysis/market",
            json={"league": "WNBA", "timeframe": "20Y"},
            headers=_auth(token),
        )
        assert resp.status_code == 422

    @patch("agents.market_analysis.MarketAnalysisAgent.generate", new_callable=AsyncMock, return_value=MOCK_MARKET_JSON)
    def test_wnba_analysis_returns_valid_shape(self, mock_gen, client: TestClient):
        token = _register_and_login(client, suffix="ma3")
        resp = client.post(
            "/api/v1/analysis/market",
            json={"league": "WNBA", "timeframe": "5Y"},
            headers=_auth(token),
        )
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert data["league"] == "WNBA"
        assert "investment_score" in data
        assert "recommendation" in data
        assert "viewership" in data
        assert "attendance" in data

    @patch("agents.market_analysis.MarketAnalysisAgent.generate", new_callable=AsyncMock, return_value=MOCK_MARKET_JSON)
    def test_nwsl_analysis(self, mock_gen, client: TestClient):
        token = _register_and_login(client, suffix="ma4")
        resp = client.post(
            "/api/v1/analysis/market",
            json={"league": "NWSL", "timeframe": "3Y"},
            headers=_auth(token),
        )
        assert resp.status_code == 200, resp.text

    def test_500_does_not_leak_exception_detail(self, client: TestClient):
        """A real exception must not expose internals in the HTTP body."""
        token = _register_and_login(client, suffix="ma5")
        with patch("agents.market_analysis.MarketAnalysisAgent.generate", new_callable=AsyncMock, side_effect=RuntimeError("secret internal error")):
            resp = client.post(
                "/api/v1/analysis/market",
                json={"league": "WNBA", "timeframe": "5Y"},
                headers=_auth(token),
            )
        assert resp.status_code == 500
        body = resp.text
        assert "secret internal error" not in body


# ---------------------------------------------------------------------------
# 2. Return Prediction
# ---------------------------------------------------------------------------

class TestReturnPrediction:

    def test_requires_auth(self, client: TestClient):
        resp = client.post("/api/v1/analysis/returns", json={
            "league": "WNBA",
            "investment_scenario": {"initial_investment": 50000000, "ownership_stake": 0.15, "investment_date": "2026-Q3"},
        })
        assert resp.status_code in (401, 403)

    def test_zero_investment_rejected(self, client: TestClient):
        token = _register_and_login(client, suffix="rp1")
        resp = client.post(
            "/api/v1/analysis/returns",
            json={
                "league": "WNBA",
                "investment_scenario": {"initial_investment": 0, "ownership_stake": 0.15, "investment_date": "2026-Q3"},
            },
            headers=_auth(token),
        )
        assert resp.status_code == 422

    def test_over_100pct_stake_rejected(self, client: TestClient):
        token = _register_and_login(client, suffix="rp2")
        resp = client.post(
            "/api/v1/analysis/returns",
            json={
                "league": "WNBA",
                "investment_scenario": {"initial_investment": 50000000, "ownership_stake": 1.5, "investment_date": "2026-Q3"},
            },
            headers=_auth(token),
        )
        assert resp.status_code == 422

    @patch("agents.return_prediction.ReturnPredictionAgent.generate", new_callable=AsyncMock, return_value=MOCK_RETURNS_JSON)
    def test_returns_valid_shape(self, mock_gen, client: TestClient):
        token = _register_and_login(client, suffix="rp3")
        resp = client.post(
            "/api/v1/analysis/returns",
            json={
                "league": "WNBA",
                "investment_scenario": {"initial_investment": 50000000, "ownership_stake": 0.15, "investment_date": "2026-Q3"},
            },
            headers=_auth(token),
        )
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert "returns" in data
        assert "scenarios" in data
        assert "risk_factors" in data


# ---------------------------------------------------------------------------
# 3. Investor Discovery
# ---------------------------------------------------------------------------

class TestInvestorDiscovery:

    def test_requires_auth(self, client: TestClient):
        resp = client.post("/api/v1/investors/discover", json={"criteria": {}, "limit": 10})
        assert resp.status_code in (401, 403)

    def test_limit_too_large_rejected(self, client: TestClient):
        token = _register_and_login(client, suffix="id1")
        resp = client.post(
            "/api/v1/investors/discover",
            json={"criteria": {}, "limit": 500},
            headers=_auth(token),
        )
        assert resp.status_code == 422

    @patch("agents.investor_discovery.InvestorDiscoveryAgent.generate", new_callable=AsyncMock, return_value=MOCK_INVESTORS_JSON)
    def test_discover_returns_valid_shape(self, mock_gen, client: TestClient):
        token = _register_and_login(client, suffix="id2")
        resp = client.post(
            "/api/v1/investors/discover",
            json={"criteria": {"sports_focus": True}, "limit": 10},
            headers=_auth(token),
        )
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert "total_found" in data
        assert "investors" in data

    def test_list_investors_invalid_type_422(self, client: TestClient):
        token = _register_and_login(client, suffix="id3")
        resp = client.get(
            "/api/v1/investors/?investor_type=NotARealType",
            headers=_auth(token),
        )
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# 4. Investor Scoring
# ---------------------------------------------------------------------------

class TestInvestorScoring:

    def test_score_nonexistent_investor_404(self, client: TestClient):
        token = _register_and_login(client, suffix="is1")
        resp = client.post(
            "/api/v1/investors/score/nonexistent-investor",
            headers=_auth(token),
        )
        assert resp.status_code == 404

    def test_requires_auth(self, client: TestClient):
        resp = client.post("/api/v1/investors/score/some-id")
        assert resp.status_code in (401, 403)


# ---------------------------------------------------------------------------
# 5. Outreach Generation
# ---------------------------------------------------------------------------

class TestOutreachGeneration:

    def test_requires_auth(self, client: TestClient):
        resp = client.post("/api/v1/outreach/generate", json={
            "investor_id": "INV_001",
            "material_type": "email",
        })
        assert resp.status_code in (401, 403)

    def test_unknown_investor_404(self, client: TestClient):
        token = _register_and_login(client, suffix="og1")
        resp = client.post(
            "/api/v1/outreach/generate",
            json={"investor_id": "DOES_NOT_EXIST", "material_type": "email"},
            headers=_auth(token),
        )
        assert resp.status_code == 404

    def test_invalid_material_type_422(self, client: TestClient):
        token = _register_and_login(client, suffix="og2")
        resp = client.post(
            "/api/v1/outreach/generate",
            json={"investor_id": "INV_001", "material_type": "brochure"},
            headers=_auth(token),
        )
        assert resp.status_code == 422


# ---------------------------------------------------------------------------
# 6. Report Generation
# ---------------------------------------------------------------------------

class TestReportGeneration:

    def test_requires_auth(self, client: TestClient):
        resp = client.post("/api/v1/reports/generate", json={
            "report_type": "market",
            "title": "Test Report",
        })
        assert resp.status_code in (401, 403)

    def test_generate_market_report(self, client: TestClient):
        token = _register_and_login(client, suffix="rg1")
        resp = client.post(
            "/api/v1/reports/generate",
            json={"report_type": "market", "title": "WNBA Market Q1 2026"},
            headers=_auth(token),
        )
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert "report_id" in data
        assert data["report_id"] > 0
        assert data["title"] == "WNBA Market Q1 2026"
        assert "executive_summary" in data

    def test_invalid_report_type_422(self, client: TestClient):
        token = _register_and_login(client, suffix="rg2")
        resp = client.post(
            "/api/v1/reports/generate",
            json={"report_type": "quarterly_review", "title": "Bad type"},
            headers=_auth(token),
        )
        assert resp.status_code == 422

    def test_list_reports_with_valid_type(self, client: TestClient):
        token = _register_and_login(client, suffix="rg3")
        resp = client.get("/api/v1/reports/?report_type=market", headers=_auth(token))
        assert resp.status_code == 200

    def test_list_reports_invalid_type_422(self, client: TestClient):
        token = _register_and_login(client, suffix="rg4")
        resp = client.get("/api/v1/reports/?report_type=invalid", headers=_auth(token))
        assert resp.status_code == 422

    def test_get_report_by_id(self, client: TestClient):
        token = _register_and_login(client, suffix="rg5")
        create = client.post(
            "/api/v1/reports/generate",
            json={"report_type": "comprehensive", "title": "Full Report"},
            headers=_auth(token),
        )
        assert create.status_code == 200
        report_id = create.json()["report_id"]
        get = client.get(f"/api/v1/reports/{report_id}", headers=_auth(token))
        assert get.status_code == 200

    def test_get_nonexistent_report_404(self, client: TestClient):
        token = _register_and_login(client, suffix="rg6")
        resp = client.get("/api/v1/reports/99999", headers=_auth(token))
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# 7. Dashboard
# ---------------------------------------------------------------------------

class TestDashboard:

    def test_metrics_requires_auth(self, client: TestClient):
        resp = client.get("/api/v1/dashboard/metrics")
        assert resp.status_code in (401, 403)

    def test_metrics_returns_valid_shape(self, client: TestClient):
        token = _register_and_login(client, suffix="dash1")
        resp = client.get("/api/v1/dashboard/metrics", headers=_auth(token))
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert "market_health" in data
        assert "investor_pipeline" in data
        assert "top_opportunities" in data
        assert "recent_insights" in data

    def test_market_trends_requires_auth(self, client: TestClient):
        resp = client.get("/api/v1/dashboard/market-trends")
        assert resp.status_code in (401, 403)

    def test_market_trends_returns_list(self, client: TestClient):
        token = _register_and_login(client, suffix="dash2")
        resp = client.get("/api/v1/dashboard/market-trends", headers=_auth(token))
        assert resp.status_code == 200
        assert "trends" in resp.json()

    def test_investor_stats_requires_auth(self, client: TestClient):
        resp = client.get("/api/v1/dashboard/investor-stats")
        assert resp.status_code in (401, 403)


# ---------------------------------------------------------------------------
# 8. Database operations (direct model tests)
# ---------------------------------------------------------------------------

class TestDatabaseOperations:

    def test_create_market_analysis_record(self, db_session: Session):
        from api.models.database import MarketAnalysis
        record = MarketAnalysis(
            league="WNBA",
            timeframe="5Y",
            investment_score=8.5,
            recommendation="Strong Buy",
            full_analysis={"league": "WNBA", "score": 8.5},
        )
        db_session.add(record)
        db_session.commit()
        db_session.refresh(record)
        assert record.id is not None
        assert record.league == "WNBA"

    def test_create_return_prediction_record(self, db_session: Session):
        from api.models.database import ReturnPrediction
        record = ReturnPrediction(
            initial_investment=50_000_000,
            ownership_stake=0.15,
            investment_date="2026-Q3",
            irr=0.32,
            roi_5_year=3.8,
            moic=4.8,
        )
        db_session.add(record)
        db_session.commit()
        db_session.refresh(record)
        assert record.id is not None
        assert record.irr == pytest.approx(0.32)

    def test_create_investor_record(self, db_session: Session):
        from api.models.database import Investor
        investor = Investor(
            external_id="TEST_INV_001",
            name="Test Capital",
            investor_type="Private Equity",
            overall_score=87.5,
            is_active=True,
        )
        db_session.add(investor)
        db_session.commit()
        db_session.refresh(investor)
        assert investor.id is not None
        assert investor.external_id == "TEST_INV_001"

    def test_investor_uniqueness_constraint(self, db_session: Session):
        from api.models.database import Investor
        from sqlalchemy.exc import IntegrityError
        i1 = Investor(external_id="DUPE_ID", name="Alpha Fund", investor_type="Private Equity")
        i2 = Investor(external_id="DUPE_ID", name="Beta Fund", investor_type="Family Office")
        db_session.add(i1)
        db_session.commit()
        db_session.add(i2)
        with pytest.raises(IntegrityError):
            db_session.commit()

    def test_create_report_record(self, db_session: Session):
        from api.models.database import Report
        report = Report(
            report_type="market",
            title="Test Report",
            executive_summary="Summary text",
            full_content={"data": "test"},
            generated_by="system",
        )
        db_session.add(report)
        db_session.commit()
        db_session.refresh(report)
        assert report.id is not None


# ---------------------------------------------------------------------------
# 9. AI Agent unit tests (offline — mocked OpenAI)
# ---------------------------------------------------------------------------

class TestAgentUnits:

    @patch("agents.base_agent.OpenAI")
    def test_base_agent_raises_without_api_key(self, mock_openai):
        from agents.base_agent import BaseAgent
        with patch("agents.base_agent.get_settings") as mock_settings:
            mock_settings.return_value.openai_api_key = None
            mock_settings.return_value.default_model = "gpt-4o"
            mock_settings.return_value.max_tokens = 4096
            mock_settings.return_value.model_temperature = 0.7
            with pytest.raises(ValueError, match="OPENAI_API_KEY"):
                BaseAgent(name="TestAgent", system_message="test")

    def test_extract_json_from_markdown_block(self):
        from agents.base_agent import BaseAgent
        with patch("agents.base_agent.get_settings") as ms:
            ms.return_value.openai_api_key = "sk-fake"
            ms.return_value.default_model = "gpt-4o"
            ms.return_value.max_tokens = 4096
            ms.return_value.model_temperature = 0.7
            with patch("agents.base_agent.OpenAI"):
                agent = BaseAgent(name="T", system_message="s")
        json_str = agent._extract_json('```json\n{"key": "value"}\n```')
        import json
        assert json.loads(json_str) == {"key": "value"}

    def test_extract_json_from_plain_response(self):
        from agents.base_agent import BaseAgent
        with patch("agents.base_agent.get_settings") as ms:
            ms.return_value.openai_api_key = "sk-fake"
            ms.return_value.default_model = "gpt-4o"
            ms.return_value.max_tokens = 4096
            ms.return_value.model_temperature = 0.7
            with patch("agents.base_agent.OpenAI"):
                agent = BaseAgent(name="T", system_message="s")
        import json
        result = agent._parse_json_response('{"a": 1}', {"a": 0})
        assert result["a"] == 1

    def test_parse_json_returns_fallback_on_garbage(self):
        from agents.base_agent import BaseAgent
        with patch("agents.base_agent.get_settings") as ms:
            ms.return_value.openai_api_key = "sk-fake"
            ms.return_value.default_model = "gpt-4o"
            ms.return_value.max_tokens = 4096
            ms.return_value.model_temperature = 0.7
            with patch("agents.base_agent.OpenAI"):
                agent = BaseAgent(name="T", system_message="s")
        result = agent._parse_json_response("not json at all", {"fallback": True})
        assert result.get("fallback") is True
        assert "parse_error" in result

    def test_trailing_comma_cleaned_before_parse(self):
        from agents.base_agent import BaseAgent
        with patch("agents.base_agent.get_settings") as ms:
            ms.return_value.openai_api_key = "sk-fake"
            ms.return_value.default_model = "gpt-4o"
            ms.return_value.max_tokens = 4096
            ms.return_value.model_temperature = 0.7
            with patch("agents.base_agent.OpenAI"):
                agent = BaseAgent(name="T", system_message="s")
        result = agent._parse_json_response('{"a": 1, "b": 2,}', {})
        assert result["a"] == 1
        assert result["b"] == 2

    @pytest.mark.asyncio
    async def test_retry_on_rate_limit(self):
        """generate_with_openai must retry up to MAX_RETRIES on RateLimitError."""
        from agents.base_agent import BaseAgent
        from openai import RateLimitError
        import httpx

        with patch("agents.base_agent.get_settings") as ms:
            ms.return_value.openai_api_key = "sk-fake"
            ms.return_value.default_model = "gpt-4o"
            ms.return_value.max_tokens = 4096
            ms.return_value.model_temperature = 0.7
            with patch("agents.base_agent.OpenAI"):
                agent = BaseAgent(name="T", system_message="s")

        mock_response = MagicMock()
        mock_response.choices = [MagicMock(message=MagicMock(content="ok"))]
        # Fail twice with RateLimitError, succeed on third
        rate_limit_err = RateLimitError(
            "rate limit",
            response=MagicMock(status_code=429, headers={}),
            body={}
        )
        agent.openai_client.chat.completions.create = MagicMock(
            side_effect=[rate_limit_err, rate_limit_err, mock_response]
        )
        with patch("asyncio.sleep", new_callable=AsyncMock):
            result = await agent.generate_with_openai("test prompt")
        assert result == "ok"
        assert agent.openai_client.chat.completions.create.call_count == 3


# ---------------------------------------------------------------------------
# 10. Security: 500 responses must not leak exception details
# ---------------------------------------------------------------------------

class TestSecurityNoLeaks:

    @patch("agents.return_prediction.ReturnPredictionAgent.generate",
           new_callable=AsyncMock, side_effect=Exception("DB password is postgres123"))
    def test_returns_500_no_leak(self, mock_gen, client: TestClient):
        token = _register_and_login(client, suffix="sec1")
        resp = client.post(
            "/api/v1/analysis/returns",
            json={
                "league": "WNBA",
                "investment_scenario": {"initial_investment": 50000000, "ownership_stake": 0.15, "investment_date": "2026-Q3"},
            },
            headers=_auth(token),
        )
        assert resp.status_code == 500
        assert "postgres123" not in resp.text

    @patch("agents.investor_discovery.InvestorDiscoveryAgent.generate",
           new_callable=AsyncMock, side_effect=Exception("api_key=sk-secret"))
    def test_discovery_500_no_leak(self, mock_gen, client: TestClient):
        token = _register_and_login(client, suffix="sec2")
        resp = client.post(
            "/api/v1/investors/discover",
            json={"criteria": {}, "limit": 5},
            headers=_auth(token),
        )
        assert resp.status_code == 500
        assert "sk-secret" not in resp.text


# ---------------------------------------------------------------------------
# 11. End-to-end workflow
# ---------------------------------------------------------------------------

class TestEndToEndWorkflow:

    @patch("agents.market_analysis.MarketAnalysisAgent.generate", new_callable=AsyncMock, return_value=MOCK_MARKET_JSON)
    @patch("agents.return_prediction.ReturnPredictionAgent.generate", new_callable=AsyncMock, return_value=MOCK_RETURNS_JSON)
    @patch("agents.investor_discovery.InvestorDiscoveryAgent.generate", new_callable=AsyncMock, return_value=MOCK_INVESTORS_JSON)
    def test_full_workflow(self, mock_disc, mock_ret, mock_mkt, client: TestClient, db_session: Session):
        """
        Full workflow:
        1. Register + Login
        2. Run market analysis
        3. Run return prediction linked to analysis
        4. Discover investors
        5. Generate a comprehensive report
        6. Verify dashboard shows data
        """
        # 1. Auth
        token = _register_and_login(client, suffix="e2e")

        # 2. Market Analysis
        mkt = client.post(
            "/api/v1/analysis/market",
            json={"league": "WNBA", "timeframe": "5Y"},
            headers=_auth(token),
        )
        assert mkt.status_code == 200, f"Market analysis failed: {mkt.text}"
        assert mkt.json()["investment_score"] == pytest.approx(8.5)
        assert mkt.json()["recommendation"] == "Strong Buy"

        # 3. Return Prediction
        ret = client.post(
            "/api/v1/analysis/returns",
            json={
                "league": "WNBA",
                "investment_scenario": {
                    "initial_investment": 50_000_000,
                    "ownership_stake": 0.15,
                    "investment_date": "2026-Q3",
                },
            },
            headers=_auth(token),
        )
        assert ret.status_code == 200, f"Return prediction failed: {ret.text}"
        assert ret.json()["returns"]["irr"] == pytest.approx(0.32)

        # 4. Investor Discovery
        disc = client.post(
            "/api/v1/investors/discover",
            json={"criteria": {"sports_focus": True}, "limit": 10},
            headers=_auth(token),
        )
        assert disc.status_code == 200, f"Discovery failed: {disc.text}"
        assert disc.json()["total_found"] == 2

        # 5. Generate Report
        report = client.post(
            "/api/v1/reports/generate",
            json={"report_type": "comprehensive", "title": "E2E Workflow Report"},
            headers=_auth(token),
        )
        assert report.status_code == 200, f"Report generation failed: {report.text}"
        assert report.json()["report_id"] > 0

        # 6. Dashboard still responds
        dash = client.get("/api/v1/dashboard/metrics", headers=_auth(token))
        assert dash.status_code == 200

        # Verify all AI mocks were called (real flow, not hardcoded)
        assert mock_mkt.called, "Market agent generate() was not called"
        assert mock_ret.called, "Return agent generate() was not called"
        assert mock_disc.called, "Discovery agent generate() was not called"
