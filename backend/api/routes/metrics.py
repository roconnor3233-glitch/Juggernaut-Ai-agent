"""
Application metrics and health check endpoints.
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Dict, Any
from datetime import datetime, timezone
import psutil
import os

from utils.auth import get_current_active_user
from api.models.user import User
from utils.database import engine
from utils.vector_db import client as chroma_client
from config.settings import get_settings

settings = get_settings()
router = APIRouter()


class HealthCheck(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    version: str
    environment: str


class SystemMetrics(BaseModel):
    """System resource metrics."""
    cpu_percent: float
    memory_percent: float
    memory_used_mb: float
    memory_total_mb: float
    disk_percent: float
    disk_used_gb: float
    disk_total_gb: float


class DatabaseMetrics(BaseModel):
    """Database connection metrics."""
    pool_size: int
    pool_checked_out: int
    pool_overflow: int
    pool_checked_in: int


class ApplicationMetrics(BaseModel):
    """Application-level metrics."""
    uptime_seconds: float
    total_requests: int
    active_users: int


class MetricsResponse(BaseModel):
    """Complete metrics response."""
    timestamp: str
    system: SystemMetrics
    database: DatabaseMetrics
    application: ApplicationMetrics
    vector_db_collections: int


# Track application start time
APP_START_TIME = datetime.now(timezone.utc)
TOTAL_REQUESTS = 0


@router.get("/health", response_model=HealthCheck)
async def health_check():
    """
    Health check endpoint.
    Returns basic application status.
    """
    return HealthCheck(
        status="healthy",
        timestamp=datetime.now(timezone.utc).isoformat(),
        version=settings.app_version,
        environment=settings.app_env
    )


@router.get("/metrics", response_model=MetricsResponse)
async def get_metrics(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get application metrics.
    Requires authentication.
    """
    # System metrics
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    system_metrics = SystemMetrics(
        cpu_percent=psutil.cpu_percent(interval=1),
        memory_percent=memory.percent,
        memory_used_mb=memory.used / (1024 * 1024),
        memory_total_mb=memory.total / (1024 * 1024),
        disk_percent=disk.percent,
        disk_used_gb=disk.used / (1024 * 1024 * 1024),
        disk_total_gb=disk.total / (1024 * 1024 * 1024)
    )
    
    # Database metrics
    pool = engine.pool
    db_metrics = DatabaseMetrics(
        pool_size=pool.size(),
        pool_checked_out=pool.checkedout(),
        pool_overflow=pool.overflow(),
        pool_checked_in=pool.checkedin()
    )
    
    # Application metrics
    uptime = (datetime.now(timezone.utc) - APP_START_TIME).total_seconds()
    app_metrics = ApplicationMetrics(
        uptime_seconds=uptime,
        total_requests=TOTAL_REQUESTS,
        active_users=1  # Simplified - would need session tracking
    )
    
    # Vector DB metrics
    try:
        collections = chroma_client.list_collections()
        vector_db_collections = len(collections)
    except Exception:
        vector_db_collections = 0
    
    return MetricsResponse(
        timestamp=datetime.now(timezone.utc).isoformat(),
        system=system_metrics,
        database=db_metrics,
        application=app_metrics,
        vector_db_collections=vector_db_collections
    )


@router.get("/metrics/system")
async def get_system_metrics(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get detailed system metrics.
    Requires authentication.
    """
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    return {
        "cpu": {
            "percent": psutil.cpu_percent(interval=1),
            "count": psutil.cpu_count(),
            "per_cpu": psutil.cpu_percent(interval=1, percpu=True)
        },
        "memory": {
            "total": memory.total,
            "available": memory.available,
            "used": memory.used,
            "percent": memory.percent
        },
        "disk": {
            "total": disk.total,
            "used": disk.used,
            "free": disk.free,
            "percent": disk.percent
        },
        "process": {
            "pid": os.getpid(),
            "threads": psutil.Process().num_threads(),
            "open_files": len(psutil.Process().open_files())
        }
    }


@router.get("/metrics/database")
async def get_database_metrics(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get database connection pool metrics.
    Requires authentication.
    """
    pool = engine.pool
    
    return {
        "pool": {
            "size": pool.size(),
            "checked_out": pool.checkedout(),
            "overflow": pool.overflow(),
            "checked_in": pool.checkedin()
        },
        "connection_info": {
            "url": str(engine.url).split('@')[1] if '@' in str(engine.url) else "hidden",
            "dialect": engine.dialect.name,
            "driver": engine.driver
        }
    }


@router.get("/metrics/vector-db")
async def get_vector_db_metrics(
    current_user: User = Depends(get_current_active_user)
):
    """
    Get vector database metrics.
    Requires authentication.
    """
    try:
        collections = chroma_client.list_collections()
        collection_stats = []
        
        for collection in collections:
            try:
                count = collection.count()
                collection_stats.append({
                    "name": collection.name,
                    "count": count,
                    "metadata": collection.metadata
                })
            except Exception as e:
                collection_stats.append({
                    "name": collection.name,
                    "error": str(e)
                })
        
        return {
            "total_collections": len(collections),
            "collections": collection_stats
        }
    except Exception as e:
        return {
            "error": str(e),
            "total_collections": 0,
            "collections": []
        }

# Made with Bob
