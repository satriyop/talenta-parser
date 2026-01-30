"""API routes for resume parsing."""

from __future__ import annotations

import asyncio

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile

from talenta_parser.api.dependencies import get_job_store, get_settings
from talenta_parser.api.job_store import JobStore
from talenta_parser.api.schemas import (
    JobStatus,
    ParseJobCreated,
    ParseJobResult,
    ParseJobStatusResponse,
    ParseResponse,
)
from talenta_parser.core.config import Settings
from talenta_parser.core.models import ExtractionMethod
from talenta_parser.core.pipeline import ParseOptions, parse_pdf
from talenta_parser.qa.report import QAReport

router = APIRouter(prefix="/api/v1", tags=["parse"])


@router.post("/parse", response_model=ParseResponse)
async def parse_sync(
    file: UploadFile = File(...),
    method: ExtractionMethod = Query(default=ExtractionMethod.TRADITIONAL),
    provider: str = Query(default="openai"),
    qa_report: bool = Query(default=False),
    settings: Settings = Depends(get_settings),
) -> ParseResponse:
    """Parse a PDF resume synchronously."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    options = ParseOptions(
        method=method,
        provider=provider,
        qa_report=qa_report,
    )

    try:
        result = await parse_pdf(content, options, settings)
    except Exception as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return ParseResponse(
        result=result.extraction,
        qa_report=result.qa_report,
    )


@router.post("/parse/async", response_model=ParseJobCreated)
async def parse_async(
    file: UploadFile = File(...),
    method: ExtractionMethod = Query(default=ExtractionMethod.TRADITIONAL),
    provider: str = Query(default="openai"),
    qa_report: bool = Query(default=False),
    settings: Settings = Depends(get_settings),
    store: JobStore = Depends(get_job_store),
) -> ParseJobCreated:
    """Start an async parse job. Returns a job ID to poll for results."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Empty file")

    job = store.create()
    store.update_status(job.id, JobStatus.PROCESSING)

    options = ParseOptions(
        method=method,
        provider=provider,
        qa_report=qa_report,
    )

    # Run in background
    asyncio.create_task(_run_parse_job(job.id, content, options, settings, store))

    return ParseJobCreated(job_id=job.id, status=JobStatus.PROCESSING)


async def _run_parse_job(
    job_id: str,
    content: bytes,
    options: ParseOptions,
    settings: Settings,
    store: JobStore,
) -> None:
    """Background task to run a parse job."""
    try:
        result = await parse_pdf(content, options, settings)
        store.complete(job_id, result.extraction, result.qa_report)
    except Exception as exc:
        store.fail(job_id, str(exc))


@router.get("/parse/{job_id}/status", response_model=ParseJobStatusResponse)
async def get_job_status(
    job_id: str,
    store: JobStore = Depends(get_job_store),
) -> ParseJobStatusResponse:
    """Get the status of an async parse job."""
    job = store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return ParseJobStatusResponse(job_id=job.id, status=job.status)


@router.get("/parse/{job_id}/result", response_model=ParseJobResult)
async def get_job_result(
    job_id: str,
    store: JobStore = Depends(get_job_store),
) -> ParseJobResult:
    """Get the result of a completed async parse job."""
    job = store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status == JobStatus.PROCESSING:
        raise HTTPException(status_code=202, detail="Job still processing")
    return ParseJobResult(
        job_id=job.id,
        status=job.status,
        result=job.result,
        error=job.error,
    )


@router.get("/parse/{job_id}/qa-report")
async def get_job_qa_report(
    job_id: str,
    store: JobStore = Depends(get_job_store),
) -> QAReport:
    """Get the QA report for a completed async parse job."""
    job = store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Job not completed")
    if not job.qa_report:
        raise HTTPException(status_code=404, detail="No QA report for this job")
    return job.qa_report
