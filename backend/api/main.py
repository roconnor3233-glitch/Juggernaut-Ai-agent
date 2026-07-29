"""
Main FastAPI application.
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from config.settings import get_settings
from utils.logger import get_logger
from utils.database import init_db
from utils.monitoring import init_sentry
from api.routes import analysis, investors, outreach, reports, dashboard, auth, rag, metrics

logger = get_logger(__name__)
settings = get_settings()

# Initialize Sentry monitoring
if settings.sentry_dsn:
    init_sentry(
        dsn=settings.sentry_dsn,
        environment=settings.app_env,
        traces_sample_rate=0.1 if settings.app_env == "production" else 1.0
    )
    logger.info("Sentry monitoring initialized")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting Juggernaut AI Agent API")
    try:
        init_db()
        logger.info("Database initialized")
    except Exception as e:
        logger.error(f"Failed to initialize database: {str(e)}")
        raise RuntimeError(f"Database initialization failed: {e}") from e

    yield

    # Shutdown — H23: dispose connection pool to prevent leaks
    from utils.database import engine as db_engine
    db_engine.dispose()
    logger.info("Shutting down Juggernaut AI Agent API")


# M19: Disable interactive docs in production — never expose /docs or /redoc externally
_is_production = settings.app_env == "production"
app = FastAPI(
    title=settings.app_name,
    version=settings.api_version,
    description="AI Agent System for Juggernaut Capital Partners",
    lifespan=lifespan,
    docs_url=None if _is_production else "/docs",
    redoc_url=None if _is_production else "/redoc",
    openapi_url=None if _is_production else "/openapi.json",
)

# H20: Rate limiting via slowapi
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.rate_limit_per_minute}/minute"])
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# H18: Restrict CORS — no wildcard methods/headers
# H21: Origins read from settings (env-configurable), not hardcoded
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept"],
)


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.api_version
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Juggernaut AI Agent API",
        "version": settings.api_version,
        "docs": "/docs",
        "health": "/health"
    }


# Include routers
app.include_router(
    auth.router,
    prefix=f"/api/{settings.api_version}",
    tags=["Authentication"]
)

app.include_router(
    analysis.router,
    prefix=f"/api/{settings.api_version}/analysis",
    tags=["Analysis"]
)

app.include_router(
    investors.router,
    prefix=f"/api/{settings.api_version}/investors",
    tags=["Investors"]
)

app.include_router(
    outreach.router,
    prefix=f"/api/{settings.api_version}/outreach",
    tags=["Outreach"]
)

app.include_router(
    reports.router,
    prefix=f"/api/{settings.api_version}/reports",
    tags=["Reports"]
)

app.include_router(
    dashboard.router,
    prefix=f"/api/{settings.api_version}/dashboard",
    tags=["Dashboard"]
)

app.include_router(
    rag.router,
    prefix=f"/api/{settings.api_version}/rag",
    tags=["RAG"]
)

app.include_router(
    metrics.router,
    prefix=f"/api/{settings.api_version}",
    tags=["Metrics"]
)


# Global exception handler — never expose internal details to clients
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle all unhandled exceptions."""
    # Use repr() + loguru positional arg to avoid f-string interpolation of
    # SQLAlchemy error messages that contain {bind_param} placeholder syntax,
    # which loguru would try to .format() and raise KeyError.
    logger.error("Unhandled exception: {}", repr(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Internal server error",
            "detail": "An unexpected error occurred. Please try again."
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )

# Made with Bob
