"""config/__init__.py — load Celery at startup"""
from .celery import app as celery_app

__all__ = ('celery_app',)
