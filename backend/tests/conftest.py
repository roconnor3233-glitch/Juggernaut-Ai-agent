"""
Pytest configuration and shared fixtures for the Juggernaut AI backend.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from unittest.mock import patch, MagicMock

# Use an in-memory SQLite DB for tests — no Postgres required
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="session")
def engine():
    return create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
    )


@pytest.fixture(scope="session")
def tables(engine):
    from api.models.database import Base
    # Import User so its table is registered on Base.metadata
    import api.models.user  # noqa: F401 — side-effect: registers User table
    Base.metadata.create_all(engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture
def db_session(engine, tables):
    """Yield a transactional DB session that is rolled back after each test."""
    connection = engine.connect()
    transaction = connection.begin()
    Session = sessionmaker(bind=connection)
    session = Session()

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    """FastAPI test client with DB dependency overridden."""
    from api.main import app
    from utils.database import get_db

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
