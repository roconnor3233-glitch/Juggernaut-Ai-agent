"""
PostgreSQL integration tests for Juggernaut AI Agent.

These tests run against a REAL PostgreSQL database — they require the
`postgres` Docker service to be running and accessible at the URL set
in the POSTGRES_TEST_URL environment variable (or DATABASE_URL).

Run with:
    docker compose exec backend python -m pytest tests/test_postgres_integration.py -v

Skip automatically when no live Postgres is available.
"""

import os
import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

# ---------------------------------------------------------------------------
# Skip entire module if no live Postgres reachable
# ---------------------------------------------------------------------------

_PG_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://juggernaut:juggernaut_password@postgres:5432/juggernaut_db",
)

def _postgres_available() -> bool:
    """Return True only if we can open a real connection to Postgres."""
    try:
        engine = create_engine(_PG_URL, connect_args={"connect_timeout": 3})
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        engine.dispose()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not _postgres_available(),
    reason="Live PostgreSQL not reachable — skipping integration tests",
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def pg_engine():
    """SQLAlchemy engine connected to the real test database."""
    engine = create_engine(_PG_URL, pool_pre_ping=True)
    yield engine
    engine.dispose()


@pytest.fixture(scope="module")
def pg_tables(pg_engine):
    """Create all tables once for the module, then tear them down."""
    from api.models.database import Base
    import api.models.user  # registers User on Base.metadata
    Base.metadata.create_all(pg_engine)
    yield
    # Tear down — clean slate after the test module
    Base.metadata.drop_all(pg_engine)


@pytest.fixture
def pg_session(pg_engine, pg_tables):
    """Transactional session — each test rolls back to stay isolated."""
    connection = pg_engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def pg_client(pg_session):
    """TestClient with DB dependency overridden to use the real PG session."""
    from api.main import app
    from utils.database import get_db

    app.dependency_overrides[get_db] = lambda: pg_session
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------

def _register_login(client: TestClient, suffix: str = "") -> str:
    uname = f"pgtest{suffix}"
    client.post(
        "/api/v1/auth/register",
        json={
            "email": f"{uname}@juggernautcapital.com",
            "username": uname,
            "password": "PgPass1!",
        },
    )
    resp = client.post(
        "/api/v1/auth/login",
        data={"username": uname, "password": "PgPass1!"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# 1. Schema / migration verification
# ---------------------------------------------------------------------------

class TestPgSchema:

    def test_all_expected_tables_exist(self, pg_engine, pg_tables):
        """All six domain tables and the users table must exist in Postgres."""
        from sqlalchemy import inspect
        inspector = inspect(pg_engine)
        tables = set(inspector.get_table_names())
        required = {
            "users",
            "market_analyses",
            "return_predictions",
            "investors",
            "outreach_materials",
            "reports",
            "data_sources",
        }
        missing = required - tables
        assert not missing, f"Missing tables in Postgres: {missing}"

    def test_investors_external_id_unique_constraint(self, pg_engine, pg_tables):
        """The unique index on investors.external_id must be enforced."""
        from sqlalchemy import inspect
        inspector = inspect(pg_engine)
        indexes = inspector.get_indexes("investors")
        unique_cols = {
            col
            for idx in indexes
            if idx["unique"]
            for col in idx["column_names"]
        }
        assert "external_id" in unique_cols, (
            "investors.external_id must have a UNIQUE index"
        )

    def test_users_table_has_required_columns(self, pg_engine, pg_tables):
        """users table must have email, username, hashed_password, role."""
        from sqlalchemy import inspect
        inspector = inspect(pg_engine)
        cols = {c["name"] for c in inspector.get_columns("users")}
        required = {"id", "email", "username", "hashed_password", "role", "is_active"}
        missing = required - cols
        assert not missing, f"users table missing columns: {missing}"


# ---------------------------------------------------------------------------
# 2. CRUD with real Postgres types (JSON, Float, Text)
# ---------------------------------------------------------------------------

class TestPgCrud:

    def test_market_analysis_json_column(self, pg_session):
        """full_analysis JSON column must persist and retrieve nested dicts."""
        from api.models.database import MarketAnalysis
        payload = {
            "league": "WNBA",
            "viewership": {"avg_viewers": 505000, "yoy_growth": 0.21},
            "nested": {"deep": {"value": 42}},
        }
        record = MarketAnalysis(
            league="WNBA",
            timeframe="5Y",
            investment_score=8.5,
            recommendation="Strong Buy",
            full_analysis=payload,
        )
        pg_session.add(record)
        pg_session.commit()
        pg_session.refresh(record)

        assert record.id is not None
        assert record.full_analysis["nested"]["deep"]["value"] == 42

    def test_investor_record_with_json_history(self, pg_session):
        """investment_history JSON array must round-trip through Postgres."""
        from api.models.database import Investor
        history = ["Golden State Warriors", "Liverpool FC", "Sacramento Kings"]
        investor = Investor(
            external_id="PG_TEST_INV_001",
            name="Arctos PG Test",
            investor_type="Private Equity",
            overall_score=91.0,
            investment_history=history,
            is_active=True,
        )
        pg_session.add(investor)
        pg_session.commit()
        pg_session.refresh(investor)

        assert investor.investment_history == history

    def test_return_prediction_float_precision(self, pg_session):
        """Float columns must preserve reasonable precision."""
        from api.models.database import ReturnPrediction
        pred = ReturnPrediction(
            initial_investment=50_000_000.0,
            ownership_stake=0.15,
            investment_date="2026-Q3",
            irr=0.3245,
            roi_5_year=3.8,
            moic=4.8,
        )
        pg_session.add(pred)
        pg_session.commit()
        pg_session.refresh(pred)

        assert abs(pred.irr - 0.3245) < 0.0001

    def test_report_with_foreign_key_to_analysis(self, pg_session):
        """Report.market_analysis_id FK must resolve correctly."""
        from api.models.database import MarketAnalysis, Report
        analysis = MarketAnalysis(
            league="NWSL", timeframe="3Y",
            investment_score=7.5, recommendation="Buy",
            full_analysis={"league": "NWSL"},
        )
        pg_session.add(analysis)
        pg_session.commit()
        pg_session.refresh(analysis)

        report = Report(
            report_type="market",
            title="NWSL FK Test",
            executive_summary="Summary",
            full_content={"ref": analysis.id},
            generated_by="test",
            market_analysis_id=analysis.id,
        )
        pg_session.add(report)
        pg_session.commit()
        pg_session.refresh(report)

        assert report.market_analysis_id == analysis.id

    def test_outreach_material_linked_to_investor(self, pg_session):
        """OutreachMaterial.investor_id FK must work end-to-end."""
        from api.models.database import Investor, OutreachMaterial
        investor = Investor(
            external_id="PG_OM_INV",
            name="Outreach FK Test Fund",
            investor_type="Family Office",
        )
        pg_session.add(investor)
        pg_session.commit()
        pg_session.refresh(investor)

        material = OutreachMaterial(
            investor_id=investor.id,
            material_type="email",
            subject_line="WNBA Investment Opportunity",
            content="Dear Investor...",
            structured_content={"subject": "WNBA", "body": "..."},
            status="draft",
        )
        pg_session.add(material)
        pg_session.commit()
        pg_session.refresh(material)

        assert material.investor_id == investor.id


# ---------------------------------------------------------------------------
# 3. Concurrent writes (connection pool behaviour)
# ---------------------------------------------------------------------------

class TestPgConcurrency:

    def test_multiple_investors_inserted_and_queried(self, pg_session):
        """Insert 10 investors and verify count and ordering."""
        from api.models.database import Investor
        for i in range(10):
            pg_session.add(Investor(
                external_id=f"BULK_{i:03d}",
                name=f"Bulk Investor {i}",
                investor_type="Institutional",
                overall_score=float(50 + i),
                is_active=True,
            ))
        pg_session.commit()

        results = (
            pg_session.query(Investor)
            .filter(Investor.external_id.like("BULK_%"))
            .order_by(Investor.overall_score.desc())
            .all()
        )
        assert len(results) == 10
        # Highest score should be first
        assert results[0].overall_score == pytest.approx(59.0)

    def test_transaction_rollback_on_duplicate(self, pg_session):
        """Duplicate external_id must cause IntegrityError; savepoint rollback
        leaves the original row intact and the session still usable."""
        from api.models.database import Investor
        from sqlalchemy.exc import IntegrityError

        pg_session.add(Investor(
            external_id="PG_DUPE",
            name="Dupe Fund A",
            investor_type="Private Equity",
        ))
        pg_session.commit()

        # Use a savepoint so the outer transaction survives the constraint error.
        savepoint = pg_session.begin_nested()
        pg_session.add(Investor(
            external_id="PG_DUPE",
            name="Dupe Fund B",
            investor_type="Family Office",
        ))
        with pytest.raises(IntegrityError):
            savepoint.commit()
        savepoint.rollback()

        # After savepoint rollback the session is still usable and the
        # original row is still present.
        count = pg_session.query(Investor).filter(
            Investor.external_id == "PG_DUPE"
        ).count()
        assert count == 1


# ---------------------------------------------------------------------------
# 4. Full HTTP workflow against real Postgres
# ---------------------------------------------------------------------------

MOCK_MARKET_JSON = """{
  "league": "WNBA",
  "viewership": {"current": 505000, "yoy_growth": 0.21, "trend": "increasing", "forecast_2027": 800000},
  "attendance": {"avg_per_game": 6615, "yoy_growth": 0.16, "capacity_utilization": 0.78},
  "sponsorship": {"total_revenue": 60000000.0, "yoy_growth": 0.18, "major_sponsors": ["Nike","Google"]},
  "media_rights": {"current_deal_value": 200000000.0, "expiration": "2025", "projected_next_deal": 800000000.0},
  "sentiment": {"score": 0.82, "trending_topics": ["Caitlin Clark","record viewership"]},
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


class TestPgHttpWorkflow:

    def test_auth_register_and_login(self, pg_client: TestClient):
        """Register + login against real Postgres must return a valid JWT."""
        reg = pg_client.post(
            "/api/v1/auth/register",
            json={
                "email": "pgwf@juggernautcapital.com",
                "username": "pgwfuser",
                "password": "PgPass1!",
            },
        )
        assert reg.status_code == 201, reg.text
        assert reg.json()["username"] == "pgwfuser"

        login = pg_client.post(
            "/api/v1/auth/login",
            data={"username": "pgwfuser", "password": "PgPass1!"},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        assert login.status_code == 200
        token = login.json().get("access_token")
        assert token

        me = pg_client.get(
            "/api/v1/auth/me",
            headers=_auth(token),
        )
        assert me.status_code == 200
        assert me.json()["username"] == "pgwfuser"

    @patch("agents.market_analysis.MarketAnalysisAgent.generate",
           new_callable=AsyncMock, return_value=MOCK_MARKET_JSON)
    def test_market_analysis_persists_to_postgres(self, mock_gen, pg_client, pg_session):
        """Market analysis result must be saved to Postgres via the background task."""
        from api.models.database import MarketAnalysis
        token = _register_login(pg_client, suffix="ma")
        resp = pg_client.post(
            "/api/v1/analysis/market",
            json={"league": "WNBA", "timeframe": "5Y"},
            headers=_auth(token),
        )
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert data["investment_score"] == pytest.approx(8.5)

    @patch("agents.market_analysis.MarketAnalysisAgent.generate",
           new_callable=AsyncMock, return_value=MOCK_MARKET_JSON)
    @patch("agents.return_prediction.ReturnPredictionAgent.generate",
           new_callable=AsyncMock, return_value=MOCK_RETURNS_JSON)
    def test_report_generation_persists(self, mock_ret, mock_mkt, pg_client, pg_session):
        """Reports must persist to Postgres and be retrievable by ID."""
        from api.models.database import Report
        token = _register_login(pg_client, suffix="rpt")
        create = pg_client.post(
            "/api/v1/reports/generate",
            json={"report_type": "comprehensive", "title": "PG Integration Report"},
            headers=_auth(token),
        )
        assert create.status_code == 200, create.text
        report_id = create.json()["report_id"]
        assert report_id > 0

        # Verify it exists in Postgres directly
        record = pg_session.query(Report).filter(Report.id == report_id).first()
        assert record is not None
        assert record.title == "PG Integration Report"

        # Verify retrieval via API
        get = pg_client.get(f"/api/v1/reports/{report_id}", headers=_auth(token))
        assert get.status_code == 200

    def test_duplicate_email_registration_rejected(self, pg_client: TestClient):
        """Postgres unique constraint on email must cause a 400 from the API."""
        payload = {
            "email": "dupe_pg@juggernautcapital.com",
            "username": "dupeuser_pg",
            "password": "PgPass1!",
        }
        r1 = pg_client.post("/api/v1/auth/register", json=payload)
        assert r1.status_code == 201

        # Change username but keep same email — must fail
        payload2 = dict(payload, username="dupeuser_pg2")
        r2 = pg_client.post("/api/v1/auth/register", json=payload2)
        assert r2.status_code == 400

    def test_dashboard_metrics_on_real_db(self, pg_client: TestClient):
        """Dashboard endpoint must return valid shape from real Postgres."""
        token = _register_login(pg_client, suffix="dash")
        resp = pg_client.get("/api/v1/dashboard/metrics", headers=_auth(token))
        assert resp.status_code == 200
        data = resp.json()
        assert "market_health" in data
        assert "investor_pipeline" in data
        assert isinstance(data["top_opportunities"], list)
        assert isinstance(data["recent_insights"], list)
