"""
Celery application configuration.
Workers process background tasks for the Juggernaut AI Agent.
"""

from celery import Celery
from config.settings import get_settings

settings = get_settings()

app = Celery(
    "juggernaut",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[],  # Add task modules here as they are created
)

app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
)

# Made with Bob
