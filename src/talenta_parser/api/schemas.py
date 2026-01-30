"""API request/response schemas."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel

from talenta_parser.core.models import ExtractionResult
from talenta_parser.qa.report import QAReport


class JobStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class ParseResponse(BaseModel):
    """Synchronous parse response."""

    result: ExtractionResult
    qa_report: QAReport | None = None


class ParseJobCreated(BaseModel):
    """Response when an async job is created."""

    job_id: str
    status: JobStatus = JobStatus.PENDING


class ParseJobStatusResponse(BaseModel):
    """Job status response."""

    job_id: str
    status: JobStatus
    progress: str | None = None


class ParseJobResult(BaseModel):
    """Job result response."""

    job_id: str
    status: JobStatus
    result: ExtractionResult | None = None
    error: str | None = None
