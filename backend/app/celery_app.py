"""Celery configuration for background video processing."""
from celery import Celery
from app.config import settings

# Create Celery instance
celery_app = Celery(
    "video_hook_finder",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/0",
    include=["app.tasks"]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes timeout
    task_soft_time_limit=240,  # 4 minutes soft timeout
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1,
)
