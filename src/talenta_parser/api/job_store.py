"""In-memory job store for async parsing jobs. Swap to Redis later."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

from talenta_parser.api.schemas import JobStatus
from talenta_parser.core.models import ExtractionResult
from talenta_parser.qa.report import QAReport


@dataclass
class Job:
    """A parse job."""

    id: str
    status: JobStatus = JobStatus.PENDING
    result: ExtractionResult | None = None
    qa_report: QAReport | None = None
    error: str | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    completed_at: datetime | None = None


class JobStore:
    """In-memory job store."""

    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}

    def create(self) -> Job:
        job_id = uuid.uuid4().hex[:12]
        job = Job(id=job_id)
        self._jobs[job_id] = job
        return job

    def get(self, job_id: str) -> Job | None:
        return self._jobs.get(job_id)

    def update_status(self, job_id: str, status: JobStatus) -> None:
        job = self._jobs.get(job_id)
        if job:
            job.status = status

    def complete(
        self,
        job_id: str,
        result: ExtractionResult,
        qa_report: QAReport | None = None,
    ) -> None:
        job = self._jobs.get(job_id)
        if job:
            job.status = JobStatus.COMPLETED
            job.result = result
            job.qa_report = qa_report
            job.completed_at = datetime.now(UTC)

    def fail(self, job_id: str, error: str) -> None:
        job = self._jobs.get(job_id)
        if job:
            job.status = JobStatus.FAILED
            job.error = error
            job.completed_at = datetime.now(UTC)
