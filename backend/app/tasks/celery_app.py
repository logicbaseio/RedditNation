"""Celery application and config."""

from celery import Celery

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "redditnation",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.monitor"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    beat_schedule={
        "run-monitor-every-2-min": {
            "task": "app.tasks.monitor.run_monitor_cycle",
            "schedule": 120.0,  # seconds
            "options": {"queue": "celery"},
        },
    },
)
