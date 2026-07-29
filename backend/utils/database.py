"""
Database connection and session management.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool
from typing import Generator
from config.settings import get_settings

settings = get_settings()

# Create database engine
# echo=False: never log SQL in production — SQL logs can expose PII and credentials
engine = create_engine(
    settings.database_url,
    pool_size=settings.database_pool_size,
    max_overflow=settings.database_max_overflow,
    pool_pre_ping=True,
    echo=False,
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency for getting database sessions.
    
    Usage in FastAPI:
        @app.get("/items")
        def read_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """
    Initialize database tables.

    In production (APP_ENV=production) alembic owns the schema — we only
    verify connectivity and skip create_all() to avoid conflicting with
    migration-managed DDL.

    In development/test, create_all() is called so the app can start
    without running migrations manually.
    """
    if settings.app_env == "production":
        # Verify the connection is reachable; schema is managed by alembic.
        with engine.connect() as conn:
            conn.execute(__import__("sqlalchemy").text("SELECT 1"))
    else:
        from api.models.database import Base
        Base.metadata.create_all(bind=engine)


def get_test_db() -> Generator[Session, None, None]:
    """
    Get database session for testing with in-memory SQLite.
    """
    from sqlalchemy import create_engine
    from api.models.database import Base
    
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Made with Bob
