"""FastAPI dependency injection."""

from __future__ import annotations

from functools import lru_cache

from talenta_parser.api.job_store import JobStore
from talenta_parser.core.config import Settings


@lru_cache
def get_settings() -> Settings:
    return Settings()


# Singleton job store
_job_store = JobStore()


def get_job_store() -> JobStore:
    return _job_store
